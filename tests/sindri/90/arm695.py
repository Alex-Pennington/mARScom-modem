"""Score private, provenance-checked 695 results. Does not certify queue identity."""
import hashlib
import json
import math
import subprocess
import sys
from collections import Counter
from pathlib import Path

PINS = {
    'core.py': '26d3b261e59b0ca408b4fb9663e2ebb6b606f97dc2498dcecaf8b8000b254a6d',
    'verify.py': '80089d132210e291d268493813ac0e3d049b1a60d3911bee12a141180f3ed52e',
}


def verify(source, folder, task, seed):
    subprocess.run([sys.executable, '-I', str(source / 'verify.py'), '--task-id', task,
                    '--seed', str(seed), '--attempt-dir', str(folder), '--exit', '0'],
                   check=True, timeout=180)
    return json.loads((folder / 'result.json').read_text())


def score(d):
    counts = Counter(seeds=1)
    for row in d['rows']:
        r, h = row['result'], row['header']
        ok = int(h['stream_ok'])
        old, new = r['stock_bits'], r['shadow_bits']
        moved = int(r['shadow_end'] != 1920)
        # Early records count even on a rejected stream.
        bad = sum(int(row['records'][i][6]) for i in r['bad_records'])
        counts.update(arms=1, accepted=ok, rejected=1-ok, stock_bits=old,
                      shadow_bits=new, new_bits=r['new_bits'], changed_marker=moved,
                      gain=int(ok and old > 0 and not new and not moved),
                      loss=int(ok and not old and (new or moved)),
                      stock_wrong=int(ok and old > 0),
                      shadow_wrong=int(ok and (new or moved)),
                      new_wrong=int(ok and not old and (new or moved)),
                      wrong_passing_records=bad,
                      prior_vetoes=sum(a[5] > 0 for a in r['actions']),
                      file_ok=int(h['whole_ok']),
                      file_wrong=int(h['whole_ok']) * (1-int(h['whole_exact'])),
                      stream_cpu=float(h['cpu_stream']), file_cpu=float(h['cpu_whole']),
                      analysis_cpu=row['analysis_cpu'])
    counts['improved_seeds'] = int(counts['gain'] > counts['loss'])
    counts['worse_seeds'] = int(counts['gain'] < counts['loss'])
    return counts


def report(counts, peak):
    a, b = counts['improved_seeds'], counts['worse_seeds']
    n = a + b
    tail = sum(math.comb(n, i) for i in range(min(a, b)+1)) / 2**n
    return dict(counts, peak_process_kib=peak, sign_two_sided=min(1, 2*tail))


def main(source, root):
    for name, pin in PINS.items():
        if hashlib.sha256((source / name).read_bytes()).hexdigest() != pin:
            raise ValueError('unexpected verifier source')
    expected = {'smoke': 6950000}
    expected.update({f'rep/{i}': 6940101+i for i in range(4)})
    expected.update({f'fresh/{i}': 6950101+i for i in range(32)})
    if {p.parent.relative_to(root).as_posix() for p in root.rglob('result.json')} != set(expected):
        raise ValueError('need exactly one canonical export per task')
    totals = {k: Counter() for k in ('replication', 'sizing', 'held_out')}
    peak = Counter()
    for task, seed in expected.items():
        d = verify(source, root / task, task, seed)
        if task == 'smoke':
            continue
        group = ('replication' if task.startswith('rep/') else
                 'sizing' if task == 'fresh/15' else 'held_out')
        totals[group].update(score(d))
        peak[group] = max(peak[group], d['peak_kib'])
    print(json.dumps({k: report(v, peak[k]) for k,v in totals.items()}, indent=2))
    failures = ('new_bits', 'changed_marker', 'loss', 'wrong_passing_records', 'shadow_wrong')
    if any(c[k] for c in totals.values() for k in failures) or not totals['held_out']['gain']:
        raise SystemExit('paired screen failed')


if __name__ == '__main__':
    main(*(Path(p).resolve() for p in sys.argv[1:]))
