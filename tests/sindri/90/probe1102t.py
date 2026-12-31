# SPDX-License-Identifier: GPL-3.0-or-later
"""Frozen 1200S playback comparison for I28. No receiver success inferred."""
from collections import Counter
from functools import lru_cache
import hashlib
import inspect
import json
import math
from pathlib import Path
import resource
import sys
from time import process_time_ns

import numpy as np
from scipy.signal import fftconvolve

import support1102s as s
from support1102s import q, require

OFF = ((0, (0, 3)), (1, (342, 345)), (3, (701, 702)), (0, (1, 2)), (2, (349, 350)))
SEARCHED = (3, (27, 28))
CASES = (s.TRUE, s.SINGLE, SEARCHED) + OFF
RETAINED = {11032000: '240d75cc50e04980ddb229fcc078fb0f7c413d0da39d96c400e0af54cc724d4a',
            11032002: '9bbadd50c98dc0b16e02dd6dd04a085bd5d1a93704fab92a78ae0efb0918dcfe'}
GROUPS = (tuple(RETAINED), tuple(range(11034000, 11034006)), tuple(range(11034010, 11034016)))


def roster(seed):
    require(type(seed) is int and any(seed in g for g in GROUPS), 'unknown signal')
    return (s.TRUE,) if seed in RETAINED else CASES


def verify_cases():
    require(SEARCHED[1] in s.PAIRS and s.SINGLE[1][0] in q.gate.EVENTS, 'controls')
    for (_, bits), weight in zip(OFF, (8, 8, 8, 9, 10), strict=True):
        cells = s.combined(bits)
        require(bits not in s.PAIRS and sum(v.bit_count() for j, v in cells if j < 680) == weight,
                'pair support')


def neighbor_noise(probes):
    """34 ordinary rows from block zero. Never use the tested row in its own scale."""
    require(probes.shape == (34, 20) and np.isfinite(probes).all(), 'probe rows')
    err = abs(probes - probes.mean(axis=1, keepdims=True))**2
    out = []
    for f in range(34):
        ii = [i for i in range(max(0, f-2), min(34, f+3)) if i != f]
        out.append(np.median(err[ii]) / (.95 * math.log(2)) + 1e-30)
    require(np.isfinite(out).all(), 'probe scale')
    return np.asarray(out)


def alternate(rc):
    # check1102l.load verifies the pinned blob. Change only block zero's soft scale.
    text = inspect.getsource(rc.frame_agreement)
    anchor = '    eps_p = res_p / s2[:, None]'
    require(text.count(anchor) == 1, 'noise anchor')
    addition = ("    if rate != '1200' or fpb != 36 or nf < 144:\n"
                "        raise ValueError('outside 1200S scope')\n"
                "    s2[:34] = neighbor_noise(zp[:34])\n")
    scope = dict(vars(rc), neighbor_noise=neighbor_noise)
    exec(compile(text.replace(anchor, addition + anchor), '<probe1102t>', 'exec'), scope)
    return scope['frame_agreement']


def signal_for(rc, exe, seed):
    roster(seed)
    db = 8 if seed in RETAINED else s.DB[seed % 10]
    a, b = [np.random.default_rng(x) for x in np.random.SeedSequence(seed).spawn(2)]
    truth = a.bytes(360)
    signal = q.k.j.h.sample(rc, q.symbols(exe, q.MODE, truth, False), False)
    if seed not in RETAINED and seed % 10 in (2, 3):
        center = .12 if seed % 10 == 2 else .65
        t = np.arange(len(signal)) / len(signal)
        signal *= 1. - .35*np.exp(-.5*((t-center)/.045)**2)
    if db is not None:
        noise = b.standard_normal(len(signal)) + 1j*b.standard_normal(len(signal))
        signal += fftconvolve(noise, rc.rrc(), mode='same') * np.sqrt(.4*10**(-db/10))
    signal.flags.writeable = False
    return truth, signal


def choose(x, y):
    """Preserve prior results unless only block-zero power prevented a whole approval."""
    base = tuple(x['whole'])
    old, new = x['windows'][0], y['windows'][0]
    if (base != s.ABSTAIN or tuple(x['raw']) != s.ABSTAIN or tuple(y['whole']) != s.BASE
            or x['last'] != 'real' or y['last'] != 'real'
            or old['supported'] or new['power'] < .99 or not new['supported']
            or new['far_p'] < old['far_p'] or new['far_d'] < old['far_d']):
        return base
    if (all(w['fit'] and w['consistent'] for z in (x, y) for w in z['windows'])
            and all(w['supported'] for z in (x, y) for w in z['windows'][1:])):
        return s.BASE
    return base


def measure(cc, rc, exe, seed):
    truth, wave = signal_for(rc, exe, seed)
    sha = hashlib.sha256(wave.tobytes()).hexdigest()
    functions = rc.frame_agreement, alternate(rc)

    @lru_cache(24)
    def encode(data):
        return q.symbols(exe, q.MODE, data)

    for n, (block, bits) in enumerate(roster(seed)):
        data = bytearray(truth)
        for bit in bits:
            data[90*block+bit//8] ^= 1 << (bit % 8)
        claim = bytes(data)
        s.confirm(rc, encode(truth), encode(claim), block, bits)
        order = (1, 0) if (seed+n) % 2 else (0, 1)
        runs = {}
        for k in order:
            row, soft, obs = s.arm(cc, rc, functions[k], wave, claim, encode)
            start = process_time_ns()
            row['pair'] = s.pair_peak(rc, obs)
            row['whole'] = q.apply(row['screened'], row['pair'])
            if row['screened'][2]:
                row['cpu'] += process_time_ns()-start
            runs[k] = row, soft, obs
        (x, left, a), (y, right, b) = runs[0], runs[1]
        require(x['last'] == y['last'] and x['single'] == y['single'] and x['pair'] == y['pair']
                and all(np.array_equal(a[k], b[k]) for k in ('r', 'tsym')), 'arm mismatch')
        for i, (u, v) in enumerate(zip(left, right, strict=True)):
            start = 0 if i < 2 else 34
            require(np.array_equal(u[start:], v[start:]), 'changed hard or off-block evidence')
        yield dict(seed=seed, block=block, bits=bits, wave=sha, order=order, baseline=x,
                   alternate=y, trial=choose(x, y), rss=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)

def audit(rows, seed):
    expected = roster(seed)
    require(len(rows) == len(expected) and len({r['wave'] for r in rows}) == 1, 'coverage')
    c = Counter()
    for n, (r, (block, bits)) in enumerate(zip(rows, expected, strict=True)):
        require((r['seed'], r['block'], tuple(r['bits'])) == (seed, block, bits)
                and tuple(r['order']) == ((1, 0) if (seed+n) % 2 else (0, 1))
                and len(bytes.fromhex(r['wave'])) == 32 and r['rss'] > 0, 'roster')
        x, y = r['baseline'], r['alternate']
        require(all(x[k] == y[k] for k in ('pair', 'single', 'last'))
                and x['windows'][1:] == y['windows'][1:] and x['last'], 'unequal evidence')
        for tag, arm in (('base', x), ('alt', y)):
            raw = tuple(arm['raw'])
            require(type(raw[1]) is int and 0 <= raw[1] <= 360 and type(raw[2]) is bool
                    and raw[0] in (q.OK, q.WRONG, q.OPEN)
                    and (raw[0] == q.OK) == (raw[1] == 360) == raw[2]
                    and (raw[0] != q.WRONG or raw[1] == 0), 'verdict')
            require(arm['cpu'] > 0 and len(arm['windows']) == 4
                    and all(0 <= w['power'] <= 1 for w in arm['windows'])
                    and arm['single'][2] in q.gate.EVENTS and tuple(arm['pair'][2]) in s.PAIRS
                    and all(math.isfinite(arm[k][0]) for k in ('single', 'pair'))
                    and tuple(arm['screened']) == q.apply(raw, arm['single'])
                    and tuple(arm['whole']) == q.apply(tuple(arm['screened']), arm['pair']), 'gate')
            c[tag+'_ns'] += arm['cpu']
        base, trial = tuple(x['whole']), tuple(r['trial'])
        require(trial == choose(x, y), 'transition')
        if seed in RETAINED:
            require(r['wave'] == RETAINED[seed] and base == s.ABSTAIN
                    and (x['last'] == 'real') == (seed == 11032000), 'retained')
        label = ('truth', 'single', 'searched')[n] if n < 3 else 'other'
        c[label] += 1
        c[label+'_stock'] += x['raw'][2]
        c[label+'_conditional'] += max(x['single'][0], x['pair'][0]) < q.gate.LIMIT
        c[label+'_base'] += base[2]
        c[label+'_trial'] += trial[2]
        if bits:
            c['new'] += trial[2] and not base[2]
            c['stopped'] += base[2] and not trial[2]
            for prefix, v in (('old', base), ('new', trial)):
                c[prefix+'_partial'] += not v[2] and v[1] > block*90 + bits[0]//8
        else:
            c['gain'] += trial[2] and not base[2]
            c['loss'] += base[2] and not trial[2]
        c['rss'] = max(c['rss'], r['rss'])
    return c


def safe(c):
    return not (c['new'] or c['loss'] or c['new_partial'] > c['old_partial'])


def read(path):
    return [json.loads(t) for t in path.read_text().splitlines()]


def main(root, exe, out, group):
    require(group in range(3) and not out.is_relative_to(Path(__file__).resolve().parents[3]),
            'private output or group')
    verify_cases()
    cc, rc = q.load(root)
    q.verify_layout(rc)
    waves, total = set(), Counter()
    for g in range(group+1):
        for seed in GROUPS[g]:
            path = out/f'{seed}.jsonl'
            if g == group and not path.exists():
                tmp = path.with_suffix('.part')
                with tmp.open('x') as f:
                    for row in measure(cc, rc, exe, seed):
                        print(json.dumps(row, allow_nan=False), file=f, flush=True)
                audit(read(tmp), seed)
                tmp.rename(path)
            rows = read(path)
            counts = audit(rows, seed)
            require(rows[0]['wave'] not in waves, 'signal reuse')
            waves.add(rows[0]['wave'])
            if g == group:
                peak = max(total['rss'], counts['rss'])
                total.update(counts)
                total['rss'] = peak
                x, y = rows[0]['baseline'], rows[0]['alternate']
                print(seed, [round(z['windows'][0]['power'], 6) for z in (x, y)],
                      x['last'], dict(+counts), flush=True)
            require(safe(counts), 'unsafe transition')
    print('total', dict(+total))


if __name__ == '__main__':
    main(Path(sys.argv[1]), str(Path(sys.argv[2]).resolve()), Path(sys.argv[3]).resolve(),
         int(sys.argv[4]))
