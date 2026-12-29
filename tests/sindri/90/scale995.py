"""Relax the two individual half-block sums while maintaining total weight."""
from pathlib import Path
import sys

import numpy as np
from scipy.optimize import linprog

from halves994 import PINS, cheapest, design, grade, read, unpack


def solve(cases):
    w = [100]*9
    cuts = []
    for _ in range(80):
        for truth, x in cases:
            gap, _, vec = cheapest(truth, x[:3840], w)
            if gap <= 0:
                cuts.append(vec)
                break
        else:
            return w
        # Normalize the eight weights together. Outside copy weight = 1/8.
        r = linprog([0]*9+[-1], A_ub=[[-v for v in row]+[1] for row in cuts],
                    b_ub=[0]*len(cuts), A_eq=[[1]*8+[0,0]], b_eq=[1],
                    bounds=[(0,None)]*8+[(.125,.125),(None,None)])
        assert r.success
        if r.fun >= 0:
            for s in range(1,100001):
                a = np.rint(-s*r.ineqlin.marginals).astype(np.int64)
                total = a @ np.asarray(cuts)
                bound = 8*max(total[:8])+total[8]
                if min(a) >= 0 and bound < 0:
                    print('excluded', a.tolist(), total.tolist(), bound)
                    return None
            raise AssertionError('no strict certificate')
        z = 800*r.x[:8]
        a = np.floor(z).astype(int)
        n = 800-int(a.sum())
        assert 0 <= n <= 8
        a[np.argsort(a-z)[:n]] += 1
        assert min(a) >= 0 and sum(a) == 800
        w = a.tolist()+[100]
    raise AssertionError('unresolved')


def pair_at(held, cache, i):
    for seed in PINS:
        key = f'{seed}-{i}'
        truth, v = read(held, key)
        yield truth, design(unpack((cache/key).read_bytes(), v))


def run(held, cache):
    for i in range(3):
        target, control = pair_at(held, cache, i)
        print(i, 'control', grade(*control, [100]*9), flush=True)
        w = solve([target])
        if w is not None:
            print('target fit', w, grade(*target,w), grade(*control,w), flush=True)
            if grade(*control,w)[0] <= 0:
                w = solve([target, control])
                if w is not None:
                    print('joint fit', w, grade(*target,w), grade(*control,w), flush=True)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    run(*map(Path, sys.argv[1:]))
