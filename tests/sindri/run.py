"""Offline reproduction for mARScom-modem issues 84 and 85."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
from pathlib import Path
import random
import statistics
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
CELLS = [(family, snr + 3*i, seed + 1000*i)
         for family, snr, seed in [('3200', 24, 3400001), ('6400', 27, 3600001)]
         for i in range(3)] + [('decoy', 24, 3500001)]


def require(ok, msg):
    if not ok:
        raise ValueError(msg)


def run84(out, full):
    d = out/'84'
    a, b = [subprocess.check_output([d/('property-'+arm)]) for arm in ('base', 'ring')]
    require(a == b and len(a) == 257285, 'decision transcript mismatch')
    digest = hashlib.sha256(a).hexdigest()
    require(digest == 'c2ee3054a22e7eed5981faa0bd71d8907e9830784e4f12d60b97af503c4921ce',
            'unexpected reference transcript')
    print('84 identical decisions:', len(a), digest, flush=True)
    rows = []
    for lag in (35, 128):
        for steps in (720, 32768):
            samples = {'base': [], 'ring': []}
            checks = set()
            for arm in ('base', 'ring', 'ring', 'base'):
                data = subprocess.check_output([d/('bench-'+arm), str(lag), str(steps),
                                                '40' if full else '2'], text=True)
                _, _, elapsed, check = data.split()
                checks.add(check)
                samples[arm].append(1000*float(elapsed))
            require(len(checks) == 1, 'benchmark checksum mismatch')
            speed = 1-statistics.mean(samples['ring'])/statistics.mean(samples['base'])
            rows.append(dict(lag=lag, steps=steps, ms=samples, reduction=speed))
            print(f'{lag=} {steps=} elapsed reduction {speed:.1%}', flush=True)
    (d/'timings.json').write_text(json.dumps(rows, indent=2))
    if full:
        subprocess.run([sys.executable, '-B', HERE/'84/replay.py', d/'base', d/'ring',
                        d/'audio', d/'replay.jsonl'], check=True)
        results = [json.loads(line) for line in (d/'replay.jsonl').read_text().splitlines()]
        require(len({r['case'] for r in results}) == 30, 'incomplete waveform panel')
        print('84 matched 30 whole and streaming pairs', flush=True)


def accepted(r):
    return int(r['second_exact'] and r['second_clean'])


def interval(strata):
    rng = random.Random(82045)
    draws = sorted(sum(sum(rng.choices(cell, k=12)) for cell in strata)
                   for _ in range(20000))
    return [round(100*draws[i]/(24*len(strata)), 2) for i in (500, 19499)]


def analyze(d, cells):
    current = d.name == 'current'
    arms = [-1, 0, 1] if current else [0, 1]
    expected = json.loads((HERE/'85/expected.json').read_text())[d.name]
    groups = {}
    for family, snr, seed in cells:
        pairs = {}
        prefix = {'3200':'continuous_', '6400':'continuous_6400_', 'decoy':'probe_decoy_'}[family]
        for line in (d/f'{seed}.jsonl').read_text().splitlines():
            row = json.loads(line)
            key = row['seed'], row['test']
            a = row['arm']
            pair = pairs.setdefault(key, {})
            require(row['snr'] == snr and a in arms and a not in pair, f'bad arm {key}')
            pair[a] = row
        keys = [(s, prefix+t) for s in range(seed, seed+12) for t in ('ordinary', 'earlier_block')]
        require(set(keys) == set(pairs), f'missing or unexpected fixtures {seed}')
        gains = 0
        deltas, costs = [], [[], []]
        for key in keys:
            p = pairs[key]
            require(sorted(p) == arms, f'incomplete pair {key}')
            x, y = p[0], p[1]
            for k in x:
                if k.startswith('first_') or k in ('wrong','min_block_snr','max_soft','second_pass_selected'):
                    require(all(p[a][k] == y[k] for a in arms), f'{key} changed {k}')
            for arm in arms:
                r = p[arm]
                require(not r['extra_clean'] and not (r['second_clean'] and not r['second_exact']),
                        f'unexpected clean report {key} arm {arm}')
            delta = accepted(y)-accepted(x)
            require(all(accepted(y) >= accepted(p[a]) for a in arms), f'lost clean recovery {key}')
            require(y['burst_count'] == x['burst_count']+delta, f'changed report count {key}')
            if family == 'decoy':
                require(not delta and y['second_start'] == x['second_start'], f'decoy change {key}')
            gains += delta
            deltas.append(delta)
            costs[delta].append(y['decode_cpu_ms']-x['decode_cpu_ms'])
        counts = [sum(accepted(p[a]) for p in pairs.values()) for a in arms]
        first_wrong = [sum(p[a]['first_clean'] and not p[a]['first_exact'] for p in pairs.values())
                       for a in arms]
        actual = dict(exact=counts, first_wrong=first_wrong, gains=gains,
                      gained_indices=[j for j,v in enumerate(deltas) if v])
        print(d.name, family, snr, actual, flush=True)
        require(actual == expected[str(seed)], f'{seed}: result differs from reference, inspect JSONL')
        strata, timing = groups.setdefault(family, ([], [[], []]))
        strata.append([sum(deltas[i:i+2]) for i in range(0,24,2)])
        for k in (0,1):
            timing[k].extend(costs[k])
    for family, (strata, timing) in groups.items():
        print(family, 'paired 95% interval (pp)', interval(strata),
              'median extra CPU ms (other, gains)',
              [round(statistics.median(x), 3) if x else None for x in timing])


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('target', choices=['84','historical','current','all'], default='all', nargs='?')
    ap.add_argument('--quick', action='store_true', help='short timing run, skip waveform grid, 24 primary pairs')
    ap.add_argument('--jobs', type=int, default=2, choices=range(1,8))
    ap.add_argument('--out', type=Path, help='new directory for generated builds and results')
    args = ap.parse_args()
    out = args.out.resolve() if args.out else Path(tempfile.mkdtemp(prefix='sindri-'))
    if args.out:
        out.mkdir(parents=True, exist_ok=False)
    print('Output:', out, flush=True)
    for target in (['84','historical','current'] if args.target == 'all' else [args.target]):
        subprocess.run(['bash', HERE/'build.sh', out, target, 'quick' if args.quick else 'replay'], check=True)
        if target == '84':
            run84(out, not args.quick)
            continue
        d = out/target
        cells = CELLS[:1] if args.quick else CELLS

        def run(cell):
            family, snr, seed = cell
            with (d/f'{seed}.jsonl').open('w') as dest:
                subprocess.run([d/'paired', str(snr), str(seed), family], stdout=dest, check=True)
        with ThreadPoolExecutor(max_workers=args.jobs) as pool:
            list(pool.map(run, cells))
        analyze(d, cells)
    print('PASS', flush=True)


if __name__ == '__main__':
    main()
