# SPDX-License-Identifier: GPL-3.0-or-later
"""I07. Evaluate partial credit with an unconstrained suffix. No modem edits."""
from collections import Counter
from functools import lru_cache
import hashlib
import json
from pathlib import Path
import re
import resource
import sys
from time import process_time_ns
from unittest.mock import patch

import numpy as np
from scipy.signal import fftconvolve

import prefix1102m as m
from check1102l import compare, load, require
from tail1102q import odds, retain

BASE = (11028000, 11028010)
DB = (5, 5, 5, 5, 5, 5, 7, None)
CASES = [('clip', d) for d in (0, 6, 8, 9, 12, 16, 20, 25)] + [('full', d) for d in (0, 6, 16)]
OK, OPEN, WRONG = 'content ok', 'content not verifiable', 'content wrong'
TARGET = (OPEN, 359, False)


def costs(rc, keep):
    """Physical first block only, relative to the supplied re-encoded claim."""
    n = m.FRAMES-2
    y, t = keep['r'][:n], keep['tsym'][:n]
    require(y.shape == t.shape == (n, 40) and np.all(np.isfinite(y)), 'symbols')
    scr = rc.SCR[np.arange(n*40) % 160].reshape(n, 40)
    require(np.all((t[:, :20]-scr[:, :20]) % 4 == 0), 'BPSK')
    z = y[:, 20:] * np.conj(rc.PSK8[scr[:, 20:]])
    probes = np.hstack((np.vstack((z[:1], z[:-1])), z))
    g = probes.mean(1)[:, None]
    power = np.median(abs(probes-g)**2, axis=1)/np.log(2) + 1e-30
    predicted = g * rc.PSK8[t[:, :20]]
    delta = abs(y[:, :20]+predicted)**2 - abs(y[:, :20]-predicted)**2
    cost = delta / np.maximum(power, np.median(power))[:, None]
    require(np.all(np.isfinite(cost)), 'invalid fit')
    order = rc.fetch_order(m.MODE)[:n*20]
    inverse = np.zeros(2*m.BITS)
    inverse[order] = np.clip(cost, -10., 10.).ravel()
    return inverse[-96:].reshape(48, 2)


def arm(cc, rc, signal, claim, encode, trial):
    observed = []
    original = rc.frame_agreement

    def capture(*args, **kwargs):
        r = original(*args, **kwargs)
        if kwargs.get('keep') is not None:
            observed.append(kwargs['keep'])
        return r

    start = process_time_ns()
    with patch.object(rc, 'frame_agreement', capture):
        before = compare(cc, rc, m.MODE, signal, claim, encode, False)[:3]
    require(len(observed) == 1, 'soft observation count')
    scores, after = None, before
    if trial and before == TARGET:
        scores = odds(costs(rc, observed[0]))
        after = (OPEN, retain(scores), False)
    return before, after, scores, process_time_ns()-start


def measure(cc, rc, exe, seed):
    db = DB[seed % 10]
    data, noise = [np.random.default_rng(x) for x in np.random.SeedSequence(seed).spawn(2)]
    truth = data.bytes(720)
    clean = m.symbols(exe, m.MODE, truth, False)
    full = m.k.j.h.sample(rc, clean, False)
    if db is not None:
        z = noise.standard_normal(len(full)) + 1j*noise.standard_normal(len(full))
        full += fftconvolve(z, rc.rrc(), mode='same') * np.sqrt(.4*10**(-db/10))
    full.flags.writeable = False
    signals = dict(full=full, clip=full[:(m.FRAMES+1)*40*rc.SPS])
    require(rc.frames_held(signals['clip'], 0, 40) == m.FRAMES, 'clip')
    waves = {k: hashlib.sha256(x.tobytes()).hexdigest() for k, x in signals.items()}

    @lru_cache(32)
    def encode(payload):
        return m.symbols(exe, m.MODE, payload)

    end = 2*m.FRAMES*40
    require(np.array_equal(encode(truth)[:end], clean[:end]), 're-encode')
    for j, (side, distance) in enumerate(CASES):
        claim = m.claim_for(truth, distance)
        m.support(clean[:end], encode(claim)[:end], distance)
        order = '10' if (seed+j) % 2 else '01'
        arms = {a: arm(cc, rc, signals[side], claim, encode, a == '1') for a in order}
        require(arms['0'][0] == arms['1'][0], 'unequal stock results')
        yield dict(seed=seed, side=side, distance=distance, order=order, wave=waves[side],
                   stock=arms['0'][1], trial=arms['1'][1], scores=arms['1'][2],
                   cpu=[arms[a][3] for a in '01'], rss=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)


def audit(rows, seeds):
    keys = [(s, j, side, d) for s in seeds for j, (side, d) in enumerate(CASES)]
    waves, groups = {}, {}
    for row, (s, j, side, d) in zip(rows, keys, strict=True):
        require([row[k] for k in ('seed', 'side', 'distance')] == [s, side, d], 'roster')
        require(row['order'] == ('10' if (s+j) % 2 else '01'), 'order')
        h = row['wave']
        require(re.fullmatch('[a-f0-9]{64}', h) and waves.setdefault((s, side), h) == h, 'pair')
        a, z = tuple(row['stock']), tuple(row['trial'])
        for v, credit, real in (a, z):
            require(type(credit) is int and 0 <= credit <= 720 and type(real) is bool, 'types')
            require(v in (OK, OPEN, WRONG) and (v == OK) == real == (credit == 720), 'verdict')
            require(v != WRONG or credit == 0, 'rejected with credit')
        if a == TARGET:
            require(z == (OPEN, retain(row['scores']), False), 'invalid change')
        else:
            require(z == a and row['scores'] is None, 'out of scope')
        require(len(row['cpu']) == 2 and all(type(c) is int and c > 0
                for c in [*row['cpu'], row['rss']]), 'resource counters')
        g = groups.setdefault((s, side), Counter())
        changed = {i//8 for i in m.event(d)[1]} if d else set()
        valid = min(changed, default=720)
        g['pairs'] += 1
        g['altered'] += d != 0
        g['full_wrong'] += d != 0 and a[2]
        g['true_whole'] += d == 0 and a[2]
        g['abstain'] += a[0] == OPEN
        g['suffix_control'] += 0 < d <= 8 and a == TARGET
        g['examined'] += a == TARGET
        g['cut'] += a != z
        g['good_bytes_lost'] += max(0, min(a[1], valid)-z[1])
        for k, arm in enumerate((a, z)):
            g[f'bad{k}'] += arm[1] > valid
            g[f'bytes{k}'] += sum(i < arm[1] for i in changed)
            g[f'cpu{k}'] += row['cpu'][k]
        g['rss'] = max(g['rss'], row['rss'])
    require(len(set(waves.values())) == len(seeds)*2, 'input reused')
    return groups


def collect(root, exe, out, index):
    cc, rc = load(root)
    require(rc.block_layout(m.MODE) == (2880, 288) and rc.TAIL == 2, 'layout')
    for seed in range(BASE[index], BASE[index]+len(DB)):
        path = out/f'{seed}.jsonl'
        if path.exists():
            audit(read(path), [seed])
            continue
        tmp = path.with_suffix('.part')
        with tmp.open('x') as f:
            for row in measure(cc, rc, exe, seed):
                print(json.dumps(row, allow_nan=False), file=f, flush=True)
        audit(read(tmp), [seed])
        tmp.rename(path)
        print(seed, flush=True)


def read(path):
    return [json.loads(line) for line in path.read_text().splitlines()]


def score(out, count):
    require(count in (1, 2), 'groups')
    seeds = [s+i for s in BASE[:count] for i in range(len(DB))]
    groups = audit([r for s in seeds for r in read(out/f'{s}.jsonl')], seeds)
    for base in BASE[:count]:
        for side in ('clip', 'full'):
            sums = sum((groups[s,side] for s in range(base, base+len(DB))), Counter())
            sums['rss'] = max(groups[s,side]['rss'] for s in range(base, base+len(DB)))
            print(base, side, dict(sums))
    for key, g in groups.items():
        if g['bad0'] or g['cut'] or g['full_wrong']:
            print('affected', key, dict(g))
    all_rows = sum(groups.values(), Counter())
    safe = not (all_rows['good_bytes_lost'] or all_rows['full_wrong'] or all_rows['bad1'])
    held = any(s >= BASE[1] and g['bad0'] > g['bad1'] for (s, side), g in groups.items())
    print('safe', safe, 'preliminary pass', bool(safe and held and all_rows['suffix_control']))


if __name__ == '__main__':
    if sys.argv[1] == 'score':
        score(Path(sys.argv[2]), int(sys.argv[3]))
    else:
        collect(Path(sys.argv[1]), str(Path(sys.argv[2]).resolve()), Path(sys.argv[3]), int(sys.argv[4]))
