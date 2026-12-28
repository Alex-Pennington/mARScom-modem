"""Score #90 offline. Input must already be authenticated. Never reads cluster state."""
import argparse
from collections import Counter, defaultdict
from hashlib import sha256
import json
import math
from pathlib import Path
import re
import subprocess
import sys
import tempfile

REQUEST = '1798451663870505266-be7caabc4662'
BUNDLE = '9537e1a00ccb9f0f80e57c6b08c28e11f82946c75a159d397c253d28a6927199'
PINS = {
    'job.yaml': 'a42aefd0dd3c29f9ba4d09204172e92758a637c460aefbc35de0a20b0aba9763',
    'common.py': 'aa8b2d34b55985fd5e56a8cecbc80f0db4abc8649ad0c330cd7b30cf4022cb48',
    'verify.py': '4c363f707b2f22653f20d686efde6168d93c4e2cf1d4a36367eaa79e34e5802a',
}
SIDES = ('whole', 'stream')


def require(ok, message):
    if not ok:
        raise ValueError(message)


def unique(pairs):
    d = dict(pairs)
    require(len(d) == len(pairs), 'duplicate JSON key')
    return d


def parse(raw):
    return json.loads(raw, object_pairs_hook=unique)


def pinned(job, tmp):
    """Use an isolated directory with only the reviewed source, no cached modules."""
    for name, digest in PINS.items():
        raw = (job / name).read_bytes()
        require(sha256(raw).hexdigest() == digest, 'pin mismatch ' + name)
        (tmp / name).write_bytes(raw)
    # Manifest syntax is fixed by its digest, including ordering and groups.
    tasks = re.findall(r'^- id: (\S+)\n  group: \S+\n  seed: (\d+)$',
                       (tmp / 'job.yaml').read_text(), re.M)
    jobs = {key: int(seed) for key, seed in tasks}
    require(len(tasks) == len(jobs) == 896, 'manifest task coverage')
    return jobs


def verified(tmp, task, seed, raw):
    """Run the exact verifier and use its deterministic per-arm transmitter inputs."""
    r = parse(raw)
    require(type(r['seed']) is int and r['task'] == task and r['seed'] == seed,
            'task identity')
    (tmp / 'result.json').write_bytes(raw)
    # No receipt bytes are loaded as Python. Only pinned modules are imported.
    code = """import json,sys
sys.path.insert(0,'.')
import verify
a=verify.setup(False)
verify.verify(a,json.loads(a.result.read_text()))
print(json.dumps({label:data.hex() for label,data in verify.arms(a)}))
"""
    p = subprocess.run([sys.executable, '-IB', '-c', code, '--task-id', task,
                        '--seed', str(seed), '--attempt-dir', '.', '--exit', '0'],
                       cwd=tmp, capture_output=True, timeout=60)
    require(p.returncode == 0, 'pinned verifier rejected ' + task)
    return r, {k: bytes.fromhex(v) for k, v in parse(p.stdout).items()}


def classify(data, e):
    b = bytes.fromhex(e['hex'])
    diffs = [x ^ y for x, y in zip(data, b)]
    bad = sum(v.bit_count() for v in diffs)
    offsets = [i for i, v in enumerate(diffs) if v]
    # Keep corruption, length and termination orthogonal.
    if not b:
        shape = 'empty'
    elif bad:
        shape = 'corrupt'
    elif len(b) < len(data):
        shape = 'prefix'
    elif len(b) > len(data):
        shape = 'extension'
    else:
        shape = 'exact'
    return dict(shape=shape, n=len(b), overlap_bit_errors=bad,
                wrong_bytes=len(offsets),
                wrong_span=[offsets[0], offsets[-1]] if offsets else None,
                complemented=bool(diffs) and all(v == 255 for v in diffs),
                ok=e['ok'], eom=e['eom'],
                **{k: e[k] for k in ('clean', 'sequence', 'sync', 'detected', 'end', 'il',
                                      'acquired', 'checksum') if k in e})


def blocks(row, data):
    pos = 0
    flags = set()
    for i, block in enumerate(row['blocks']):
        b = bytes.fromhex(block['hex'])
        passing = block['pass'] == '1'
        if passing and b != data[pos:pos + len(b)]:
            flags.add('wrong_block')
            if i < row['early']:
                flags.add('early_wrong_block')
        if block['last'] == '1':
            flags.add('last')
            if passing:
                flags.add('passing_last')
                if not b:
                    flags.add('empty_passing_last')
        if block['eom'] == '1':
            flags.add('block_eom')
        pos += len(b)
    if not row['blocks_equal']:
        flags.add('block_stream_difference')
    if row['fallback']:
        flags.add('fallback')
    return flags


def observe(row, data, label, side, family):
    events = [classify(data, e) for e in row[side]]
    serial_stream = family == 'A' and side == 'stream'
    flags = blocks(row, data) if serial_stream else set()
    if not events:
        flags.add('no_event')
    if len(events) > 1:
        flags.add('multiple_events')
    cut = label.endswith(('-mid', '-late'))
    for event in events:
        shape, ok = event['shape'], event['ok']
        flags.add(('accepted_' if ok else 'rejected_') + shape)
        if event['eom']:
            flags.add('eom')
            if shape != 'exact':
                flags.add('nonexact_eom')
        if family == 'A':
            if event['sequence']:
                flags.add('explicit')
                if ok and shape != 'exact':
                    flags.add('accepted_nonexact_explicit')
            elif event['eom']:
                flags.add('heuristic')
            if serial_stream and 'passing_last' in flags and not event['sequence']:
                flags.add('passing_last_no_sequence')
                if ok and shape == 'prefix':
                    flags.add('accepted_prefix_last_no_sequence')
        if ok and shape != 'exact':
            flags.add('wrong')
            if cut:
                flags.add('cut_wrong')
            if event['n'] < len(data):
                flags.add('accepted_shorter')
            if event['complemented']:
                flags.add('accepted_complement')
        if family == 'C' and ok:
            flags.add(('clean_' if event['clean'] else 'unclean_') +
                      ('exact' if shape == 'exact' else 'wrong'))
    if 'accepted_exact' in flags and 'wrong' in flags:
        flags.add('mixed')
    # A cut and corruption can co-occur. Never add the two counts together.
    short = cut and 'accepted_shorter' in flags
    corrupt = 'accepted_corrupt' in flags or 'early_wrong_block' in flags
    if short or corrupt:
        flags.add('short_cut_or_corrupt')
    if short and corrupt:
        flags.add('short_cut_and_corrupt')
    return dict(events=events, flags=sorted(flags), pcm=row['pcm'],
                expected=len(data), stop=row['stop'], frames=row['frames'])


def paired(label):
    if label in ('full', 'short', 'legacy'):
        return []
    change, cut = label.split('-')
    refs = ['full']
    if change != 'none' and cut != 'full':
        refs.extend([change + '-full', 'none-' + cut])
    if change in ('step', 'ramp'):
        refs.append('dip-' + cut)
    return refs


def interval(k, n):
    """Wilson two-sided 95%, plus exact one-sided upper limit when k is zero."""
    require(0 <= k <= n and n > 0, 'denominator')
    p, z = k/n, 1.959963984540054
    d = 1 + z*z/n
    center = (p + z*z/(2*n))/d
    half = z*math.sqrt((p*(1-p) + z*z/(4*n))/n)/d
    v = dict(events=k, rate=p, wilson95=[max(0., center-half), min(1., center+half)])
    if not k:
        v['upper95_zero'] = -math.expm1(math.log(.05)/n)
    return v


def metrics(family, side):
    keys = ('accepted_exact wrong accepted_prefix accepted_shorter accepted_corrupt '
            'accepted_extension accepted_empty accepted_complement cut_wrong '
            'rejected_prefix rejected_empty nonexact_eom short_cut_or_corrupt '
            'short_cut_and_corrupt no_event mixed multiple_events eom').split()
    if family == 'A':
        keys += ['explicit', 'heuristic', 'accepted_nonexact_explicit']
        if side == 'stream':
            keys += ('last passing_last empty_passing_last block_eom fallback wrong_block '
                     'early_wrong_block passing_last_no_sequence accepted_prefix_last_no_sequence '
                     'block_stream_difference').split()
    if family == 'C':
        keys += ['clean_wrong', 'unclean_wrong', 'clean_exact', 'unclean_exact']
    return keys


def summarize(jobs, checked):
    cells = defaultdict(list)
    missing = []
    details = {}
    for task, seed in jobs.items():
        if task not in checked:
            missing.append(task)
        if task == 'check':
            continue
        kind, mode, _ = task.split('/')
        cells[kind, mode].append(task)
        if task not in checked:
            continue
        r, truth = checked[task]
        family = mode[0] if mode[0] in 'CD' else 'A'
        details[task] = dict(seed=seed, paths={
            side: {label: observe(row, truth[label], label, side, family)
                   for label, row in r['rows']} for side in SIDES})
    report = []
    for (kind, mode), expected in sorted(cells.items()):
        family = mode[0] if mode[0] in 'CD' else 'A'
        panel = 'targeted' if kind in ('marked', 'clip') else 'ordinary'
        ids = [key for key in expected if key in checked]
        cell = dict(panel=panel, condition=kind, mode=mode, planned=len(expected),
                    verified=len(ids), paths={})
        report.append(cell)
        if not ids:
            continue
        for side in SIDES:
            arms = cell['paths'][side] = {}
            rows = [details[key]['paths'][side] for key in ids]
            for label in rows[0]:
                counts = Counter(k for r in rows for k in r[label]['flags'])
                outcomes = {k: interval(counts[k], len(ids)) for k in metrics(family, side)}
                comparisons = {}
                for ref in paired(label):
                    pairs = [(set(r[ref]['flags']), set(r[label]['flags'])) for r in rows]
                    exact = 'accepted_exact'
                    comparisons[ref] = dict(
                        n=len(pairs),
                        exact_loss=sum(exact in a and exact not in b for a, b in pairs),
                        exact_gain=sum(exact not in a and exact in b for a, b in pairs),
                        new_wrong=sum('wrong' not in a and 'wrong' in b for a, b in pairs),
                        exact_to_wrong=sum(exact in a and exact not in b and 'wrong' in b
                                           for a, b in pairs))
                arms[label] = dict(outcomes=outcomes, versus=comparisons)
    return dict(missing=sorted(missing), smoke_verified='check' in checked,
                cells=report, details=details)


def index_entries(index, jobs):
    require(index['request'] == REQUEST and index['manifest'] == PINS['job.yaml']
            and index['bundle'] == BUNDLE, 'wrong study or build')
    seen = set()
    for entry in index['accepted']:
        key = entry['task']
        require(key in jobs and key not in seen, 'duplicate or unknown task')
        require(type(entry['exit']) is int and entry['exit'] == 0, 'nonzero task status')
        seen.add(key)
        yield key, entry['sha256']


def audit(job, root):
    with tempfile.TemporaryDirectory() as d:
        tmp = Path(d)
        jobs = pinned(job, tmp)
        checked = {}
        index = parse((root / 'index.json').read_bytes())
        for key, digest in index_entries(index, jobs):
            file = root / key / 'result.json'
            require(file.resolve().is_relative_to(root.resolve()), 'path outside export')
            raw = file.read_bytes()
            require(sha256(raw).hexdigest() == digest, 'result digest mismatch ' + key)
            checked[key] = verified(tmp, key, jobs[key], raw)
        report = summarize(jobs, checked)
        report.update(request=REQUEST, bundle=BUNDLE, manifest=PINS['job.yaml'])
        return report


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('job', type=Path)
    parser.add_argument('export', type=Path)
    args = parser.parse_args()
    report = audit(args.job, args.export)
    json.dump(report, sys.stdout, allow_nan=False)
    print()
    sys.exit(2 if report['missing'] else 0)
