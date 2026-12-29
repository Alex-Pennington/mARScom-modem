"""Find every inclusion-minimal closed conflict in block 7 using interval containment."""
from pathlib import Path
import sys

import numpy as np
from scipy.optimize import linprog

from cone993 import EDGES, PINS, encode, flip
from span1000 import enumerate_masks, vectors


def closest(rel, lo, end, w):
    # Nonzero XOR trellis. Permit first divergence anywhere and require state 0.
    costs, words = [None]*64, [0]*64
    v = (rel[2*lo:2*end] @ w).tolist()
    for j,(a,b) in enumerate(zip(v[::2],v[1::2])):
        nxt, paths = [None]*64, [0]*64
        nxt[32], paths[32] = a+b, 1 << j
        for s,t,k,x,y in EDGES:
            if costs[s] is None:
                continue
            d = costs[s]+a*x+b*y
            if nxt[k] is None or d < nxt[k]:
                nxt[k], paths[k] = d, words[s] | (t<<j)
        costs, words = nxt, paths
    assert words[0] and words[0] >> (end-lo-6) == 0
    return costs[0], [lo+j for j in range(end-lo-6) if (words[0]>>j)&1]


def interval(data, lo, end):
    truth, rows, table, rel = data
    w = [1]*4
    paths, cuts = [], []
    for _ in range(64):
        gap, bits = closest(rel, lo, end, w)
        if lo == 632 and end == 654:
            assert gap == int((table @ w).min())
        if gap > 0:
            return True, (w,gap)
        rival = flip(truth,bits)
        diff = np.array(list(encode(rival)))-np.array(list(encode(truth)))
        assert not diff[:2*lo].any() and not diff[2*end:].any()
        vec = (2*diff @ rows).tolist()
        assert sum(x*y for x,y in zip(w,vec)) == gap and vec not in cuts
        paths.append(bits)
        cuts.append(vec)
        r = linprog([0]*4+[-1], A_ub=[[-v for v in row]+[1] for row in cuts],
                    b_ub=np.zeros(len(cuts)), A_eq=[[1]*4+[0]], b_eq=[1],
                    bounds=[(0,None)]*4+[(None,None)])
        assert r.success
        if r.x[-1] <= 1e-8:
            for scale in range(1,100001):
                k = np.rint(-scale*r.ineqlin.marginals).astype(np.int64)
                if min(k) >= 0 and any(k) and max(k @ cuts) <= 0:
                    return False, ([(int(a),p) for a,p in zip(k,paths) if a],(k @ cuts).tolist())
            raise ValueError('certificate')
        w = np.rint(1000000*r.x[:4]).astype(int).tolist()
    raise ValueError('iterations')


def scan(data):
    # Earliest excluded end is monotone as the start moves to the right.
    # For each such end retain only the latest excluded start.
    if interval(data,630,720)[0]:
        return {}
    minimal = {}
    end = 637
    for lo in range(630,714):
        end = max(end, lo+7)
        while end <= 720:
            ok, proof = interval(data,lo,end)
            if not ok:
                minimal[end] = lo, proof
                break
            end += 1
        else:
            break
    return minimal


def run(held,cache):
    _, code = enumerate_masks()
    for seed in PINS:
        for i in range(3):
            key = f'{seed}-{i}'
            truth, rows, table = vectors(held,cache,key,code)
            rel = 2*(1-2*np.array(list(encode(truth))))[:,None]*rows
            data = truth,rows,table,rel
            ok, _ = interval(data,632,654)
            assert ok == (seed == 9680102 or i == 2)
            minimal = scan(data)
            if not ok:
                assert minimal[649][0] == 632
            hits = []
            for end,(lo,proof) in minimal.items():
                assert interval(data,lo+1,end)[0] and interval(data,lo,end-1)[0]
                print(key,lo,end-1,proof)
                if not hits or hits[-1] <= lo:
                    hits.append(end-1)
            print(key,'boundaries',hits,flush=True)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    run(*map(Path,sys.argv[1:]))
