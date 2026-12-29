"""Separate each recording's nonnegative repeat weights using complete wrong paths."""
from pathlib import Path
import sys

import numpy as np
from scipy.optimize import linprog

from count941 import EDGES, best, encode, metric
from repeat990 import PINS, flip, read, unpack


def cheapest(truth, rows, weights):
    # Difference trellis. A separate zero path can diverge at every bit.
    assert min(weights) >= 0 and 0 < sum(weights) <= 1100
    v = (rows @ weights).tolist()
    rel = [2*x*(1-2*b) for x,b in zip(v, encode(truth), strict=True)]
    inf = 10**12
    cost, word = [inf]*64, [0]*64
    for j in range(len(truth)):
        a,b = rel[2*j:2*j+2]
        nxt, paths = [inf]*64, [0]*64
        nxt[32], paths[32] = a+b, 1 << j
        for s,t,k,x,y in EDGES:
            if cost[s] == inf:
                continue
            d = cost[s]+a*x+b*y
            if d < nxt[k]:
                nxt[k], paths[k] = d, word[s] | (t<<j)
        cost, word = nxt, paths
    gap = min(cost)
    mask = word[cost.index(gap)]
    assert mask
    bits = [j for j in range(len(truth)) if (mask >> j)&1]
    rival = flip(truth, bits)
    vec = [metric(rival,c)-metric(truth,c) for c in rows.T.tolist()]
    assert gap == sum(x*y for x,y in zip(vec, weights, strict=True))
    first, second = best(v)[:2]
    ref = metric(truth,v)
    assert gap == (first if first < ref else second)-ref
    return gap, bits, vec


def solve(truth, rows):
    cuts = []
    weights = [1]*4
    for _ in range(48):
        gap, bits, vec = cheapest(truth, rows, weights)
        if gap > 0:
            print('fit', weights, gap)
            return
        cuts.append((bits, vec))
        # Maximize the minimum gap on known rivals. Floating point proposes
        # weights or multipliers only. Both conclusions require integer checks.
        a = [[-x for x in v]+[1] for _,v in cuts]
        r = linprog([0]*4+[-1], A_ub=a, b_ub=[0]*len(a),
                    A_eq=[[1,1,1,1,0]], b_eq=[1], bounds=[(0,None)]*4+[(None,None)])
        assert r.success
        if r.fun >= 0:
            for scale in range(1, 100001):
                coeff = np.rint(-scale*r.ineqlin.marginals).astype(int).tolist()
                if min(coeff) < 0 or not any(coeff):
                    continue
                total = [sum(c*v[k] for c,(_,v) in zip(coeff,cuts,strict=True))
                         for k in range(4)]
                if max(total) < 0:
                    for c,(bits,vec) in zip(coeff,cuts,strict=True):
                        if c:
                            print(c, bits, vec)
                    print('excluded', total)
                    return
            raise AssertionError('no strict integer certificate')
        weights = np.rint(1000*r.x[:4]).astype(int).tolist()
    raise AssertionError('unresolved')


def run(held, cache):
    for seed in PINS:
        for i in range(3):
            key = f'{seed}-{i}'
            truth, v = read(held, key)
            rows = unpack((cache/key).read_bytes(), v)
            assert len(truth) == 1920
            print(key, flush=True)
            solve(truth, rows[:3840])


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    run(*map(Path, sys.argv[1:]))
