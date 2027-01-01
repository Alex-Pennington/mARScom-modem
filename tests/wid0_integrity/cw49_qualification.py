# SPDX-License-Identifier: GPL-3.0-or-later
"""Recount already authenticated CW49 qualification exports. Never runs the modem."""
from collections import Counter, defaultdict
from hashlib import sha256
import json
from math import comb
from pathlib import Path
import sys

VERIFY = '71423469d66fce97db5cf46ff0f6ffbee898a0509289c1bc65fb1b8c84b68ff2'
STRESS = ('dual', 'dip', 'third', 'combined')
CHANNEL = STRESS + ('clean', 'other', 'cut', 'null', 'nullcw', 'partial')
HEADER = ('lsingle', 'lnine', 'lcut', 'ssingle', 'snine', 'scut')
ARMS = ('native', 'prior', 'split', 'trial')


def roster():
    yield 'smoke', 27439904, 'smoke', 0
    for i in range(256):
        for m in CHANNEL:
            for n in (27400004 + 100*i, 27400005 + 100*i):
                yield f'{m}-{n}', n, 'channel', i
    for i in range(64):
        n = 27430004 + 100*i
        for m in HEADER:
            yield f'{m}-{n}', n, 'header', i


def sign(deltas):
    wins = sum(d > 0 for d in deltas)
    losses = sum(d < 0 for d in deltas)
    n = wins + losses
    p = min(1, 2 * sum(comb(n, k) for k in range(min(wins, losses)+1)) / 2**n)
    half = len(deltas)//2
    return dict(wins=wins, losses=losses, ties=len(deltas)-n, p=p,
                net=[sum(deltas[:half]), sum(deltas[half:])])


def upper95(k, n):
    """One-sided exact binomial upper limit on draws with any wrong."""
    if not 0 <= k <= n or n == 0:
        raise ValueError('invalid denominator')
    if k == n:
        return 1.
    lo, hi = 0., 1.
    for _ in range(64):
        p = (lo+hi)/2
        if sum(comb(n, j)*p**j*(1-p)**(n-j) for j in range(k+1)) > .05:
            lo = p
        else:
            hi = p
    return hi


def state(r, arm):
    x = r[arm]
    c = x['counts']
    if not c[6]:
        return 'M'
    mode = r['mode']
    raw = 50 if mode in HEADER[:3] else 83 if mode in HEADER[3:] or mode == 'other' else 17
    n = 15 - r['seed'] % 2
    ok = (c[:8] == [1, 1, int(raw == 83), 3 if raw == 50 else 1, 7, 1, 1, n*8]
          and c[8] > 0 and x['raw'] == raw and x['size'] == n and x['payload'] == r['truth'])
    return 'E' if ok else 'W'


def analyze(rows):
    counts, costs = defaultdict(Counter), defaultdict(Counter)
    flags, noise = Counter(), Counter()
    delta = {a: [0]*256 for a in ARMS[:-1]}
    wrong = set()
    paired = defaultdict(Counter)
    peak = 0
    expected = iter(roster())
    for r, series, i in rows:
        if next(expected, None) != (r['task'], r['seed'], series, i):
            raise ValueError('unexpected row or order')
        mode = r['mode']
        peak = max(peak, r['peak_kib'])
        if r['gate'] != 'checked':
            flags['scorer_hold'] += 1
        states = ''.join(state(r, a) for a in ARMS)
        if series == 'smoke':
            if states != 'EEEE':
                flags['smoke'] += 1
            continue
        block = costs[f'{series}-{i//16:02}']
        for k in ('cpu_ns', 'trial_ns'):
            block[k] += r[k]
        counts[f"{mode}-{15-r['seed']%2}"][states] += 1
        if states[-1] == 'W':
            flags['trial_wrong'] += 1
            if series == 'channel':
                wrong.add(i)
        if 'E' in states[:-1] and states[-1] != 'E':
            flags['exact_loss'] += 1
        if mode.startswith('null'):
            a, b = (r[key]['counts'] for key in ('native', 'trial'))
            for j, tag in ((1, 'id'), (5, 'attempt'), (6, 'end')):
                noise['native_'+tag] += a[j]
                noise['trial_'+tag] += b[j]
                noise['removed_'+tag] += int(a[j] and not b[j])
            noise['rejections'] += r['rejected']
            if b[1] or b[5] or b[6]:
                flags['unsafe_noise'] += 1
            continue
        if r['split'] != r['trial'] or r['rejected']:
            flags['guard_changed_signal'] += 1
        if mode in STRESS:
            for arm, before in zip(ARMS[:-1], states):
                paired[arm][before + states[-1]] += 1
                delta[arm][i] += (states[-1] == 'E') - (before == 'E')
        elif mode.endswith('cut') or mode == 'partial':
            if states != 'MMMM':
                flags['cut'] += 1
        elif states != 'EEEE':
            flags['positive'] += 1
    if next(expected, None) is not None:
        raise ValueError('incomplete evidence')
    ratios = {g: b['trial_ns']/b['cpu_ns'] for g, b in costs.items()}
    if len(ratios) != 20 or any(2*b['trial_ns'] > 3*b['cpu_ns'] for b in costs.values()):
        flags['block_cpu_or_coverage'] += 1
    if peak > 65536:
        flags['peak_rss'] += 1
    tests = {}
    for arm in ('native', 'prior'):
        test = tests[arm] = sign(delta[arm])
        if test['p'] >= .05 or test['wins'] <= test['losses'] or min(test['net']) <= 0:
            flags['no_gain_vs_'+arm] += 1
            break
    return dict(decision='hold' if flags else 'panel_only', reasons=flags, arms=ARMS,
                stress_pairs=paired, by_mode_length=counts, tests=tests, noise=noise,
                channel_draws_with_wrong=len(wrong), upper95=upper95(len(wrong), 256),
                block_cpu=ratios, peak_kib=peak)


def audit(root, verifier):
    source = verifier.read_bytes()
    if sha256(source).hexdigest() != VERIFY:
        raise ValueError('wrong verifier revision')
    namespace = {'__name__': 'frozen_verifier'}
    exec(compile(source, 'verify.py', 'exec'), namespace)
    paths = {p.parent.name: p for p in root.glob('*/result.json') if p.is_file()}
    if set(paths) != {task for task, *_ in roster()}:
        raise ValueError('incomplete or unexpected task set')
    def rows():
        for task, seed, series, i in roster():
            path = paths[task]
            namespace['verify'](task, str(seed), path.parent, '0')
            yield json.loads(path.read_bytes(), object_pairs_hook=namespace['unique']), series, i
    return analyze(rows())


if __name__ == '__main__':
    result = audit(Path(sys.argv[1]), Path(sys.argv[2]))
    print(json.dumps(result, sort_keys=True, indent=2))
    sys.exit(3 if result['decision'] == 'hold' else 0)
