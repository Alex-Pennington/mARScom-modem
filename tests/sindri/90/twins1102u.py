# SPDX-License-Identifier: GPL-3.0-or-later
"""I28 input contrast only. Replay saved dipped decisions without rescoring."""
from collections import Counter
from functools import lru_cache
import hashlib
import json
from pathlib import Path
import resource
import sys
from time import process_time_ns

import numpy as np
from scipy.signal import fftconvolve

import probe1102t as t
from probe1102t import s, q, require

GROUPS = ((11034002, 11034003, 11034012, 11034013),
          range(11035000, 11035004), range(11035010, 11035014))


def twins(rc, exe, seed):
    a, b = [np.random.default_rng(x) for x in np.random.SeedSequence(seed).spawn(2)]
    truth = a.bytes(360)
    wave = q.k.j.h.sample(rc, q.symbols(exe, q.MODE, truth, False), False)
    z = b.standard_normal(len(wave)) + 1j*b.standard_normal(len(wave))
    noise = fftconvolve(z, rc.rrc(), mode='same') * np.sqrt(.4*10**(-8/10))
    center = .65 if seed % 2 else .12
    u = (np.arange(len(wave)) / len(wave) - center) / .045
    pair = (wave * (1. - .35*np.exp(-.5*u**2)) + noise, wave + noise)
    for y in pair:
        y.flags.writeable = False
    return truth, pair


def measure(cc, rc, exe, truth, wave, *, cases=t.CASES):
    @lru_cache(24)
    def encode(data):
        return q.symbols(exe, q.MODE, data)

    for block, bits in cases:
        data = bytearray(truth)
        for bit in bits:
            data[90*block+bit//8] ^= 1 << (bit % 8)
        claim = bytes(data)
        s.confirm(rc, encode(truth), encode(claim), block, bits)
        x, _, obs = s.arm(cc, rc, rc.frame_agreement, wave, claim, encode)
        start = process_time_ns()
        x['pair'] = s.pair_peak(rc, obs)
        x['whole'] = q.apply(x['screened'], x['pair'])
        if x['screened'][2]:
            x['cpu'] += process_time_ns()-start
        yield dict(block=block, bits=bits, baseline=x)


def audit(rows):
    require(len(rows) == len(t.CASES), 'coverage')
    c = Counter()
    for r, (block, bits) in zip(rows, t.CASES, strict=True):
        x = r['baseline']
        require((r['block'], tuple(r['bits'])) == (block, bits)
                and tuple(x['screened']) == q.apply(tuple(x['raw']), x['single'])
                and tuple(x['whole']) == q.apply(tuple(x['screened']), x['pair'])
                and x['cpu'] > 0 and len(x['windows']) == 4
                and all(0 <= w['power'] <= 1 for w in x['windows']), 'record')
        _, credit, whole = x['whole']
        require(type(whole) is bool and type(credit) is int and
                0 <= credit <= 360 and (credit == 360) == whole, 'credit')
        c['ns'] += x['cpu']
        if bits:
            c['altered'] += 1
            c['false'] += whole
            c['partial'] += not whole and credit > block*90+bits[0]//8
        else:
            c['approved'] += whole
    return c


def failed(x):
    return {i for i, w in enumerate(x['windows']) if not w['supported']}


def main(root, exe, old, out, group):
    require(group in range(3) and not out.is_relative_to(Path(__file__).resolve().parents[3])
            and old != out, 'scope')
    t.verify_cases()
    cc, rc = q.load(root)
    q.verify_layout(rc)
    seen = set()
    totals = [Counter(), Counter()]
    for g in range(group+1):
        for seed in GROUPS[g]:
            truth, pair = twins(rc, exe, seed)
            arms = {}
            for k in ((1, 0) if seed % 2 and g else (0, 1)):
                sha = hashlib.sha256(pair[k].tobytes()).hexdigest()
                require(sha not in seen, 'reuse')
                seen.add(sha)
                if g == k == 0:
                    rows = t.read(old/f'{seed}.jsonl')
                    t.audit(rows, seed)
                    require(rows[0]['wave'] == sha, 'different dip')
                else:
                    path = out/f'{seed}-{k}.json'
                    if g == group and not path.exists():
                        tmp = path.with_suffix('.part')
                        with tmp.open('x') as f:
                            rows = list(measure(cc, rc, exe, truth, pair[k]))
                            audit(rows)
                            json.dump([seed, k, sha, rows], f, allow_nan=False)
                        tmp.rename(path)
                    n, arm, digest, rows = json.loads(path.read_text())
                    require((n, arm, digest) == (seed, k, sha), 'stale')
                counts = audit(rows)
                arms[k] = rows[0]['baseline']
                if g == group:
                    totals[k].update(counts)
            if g == group:
                for k in range(2):
                    x = arms[k]
                    print(seed, k, x['whole'][1], x['last'], sorted(failed(x)),
                          [round(w['power'], 6) for w in x['windows']],
                          [i for i, w in enumerate(x['windows'])
                           if not (w['fit'] and w['consistent'])], flush=True)
    print([dict(c) for c in totals], resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)


if __name__ == '__main__':
    main(Path(sys.argv[1]), str(Path(sys.argv[2]).resolve()), Path(sys.argv[3]).resolve(),
         Path(sys.argv[4]).resolve(), int(sys.argv[5]))
