"""Oracle feasibility for two equal-total mixtures in 150S block seven."""
from pathlib import Path
import sys

import numpy as np
from scipy.optimize import linprog

from cone993 import PINS, cheapest, read, unpack
from split979 import delta
from support929 import observe


def design(rows):
    x = np.zeros((len(rows), 9), dtype=np.int64)
    x[:,8] = rows.sum(axis=1)
    x[1260:1440,8] = 0
    x[1260:1350,:4] = rows[1260:1350]
    x[1350:1440,4:8] = rows[1350:1440]
    assert np.array_equal(x @ np.ones(9,dtype=int), rows.sum(axis=1))
    return x


def quantize(x):
    z = 400*np.asarray(x)
    a = np.floor(z).astype(int)
    n = 400-int(a.sum())
    assert 0 <= n <= 4
    a[np.argsort(a-z)[:n]] += 1
    assert min(a) >= 0 and sum(a) == 400
    return a.tolist()


def solve(truth, x):
    w = [100]*9
    cuts = []
    for _ in range(60):
        gap, bits, vec = cheapest(truth, x[:3840], w)
        if gap > 0:
            return w
        cuts.append(vec)
        mat = [[-v for v in row]+[1] for row in cuts]
        eq = [[1]*4+[0]*6, [0]*4+[1]*4+[0]*2]
        r = linprog([0]*9+[-1], A_ub=mat, b_ub=[0]*len(mat),
                    A_eq=eq, b_eq=[1,1], bounds=[(0,None)]*8+[(.25,.25),(None,None)])
        assert r.success
        if r.fun >= 0:
            for s in range(1,10001):
                a = np.rint(-s*r.ineqlin.marginals).astype(np.int64)
                total = a @ np.asarray(cuts)
                bound = 4*(max(total[:4])+max(total[4:8]))+total[8]
                if min(a) >= 0 and bound < 0:
                    print('excluded', a.tolist(), total.tolist(), bound)
                    return None
            raise AssertionError('no certificate')
        w = quantize(r.x[:4])+quantize(r.x[4:8])+[100]
    raise AssertionError('unresolved')


def grade(truth, x, w):
    gap, _, _ = cheapest(truth, x[:3840], w)
    early, full, _ = observe((x @ w).tolist(), 1920)
    return gap, len(delta(early, truth)), len(delta(full, truth))


def run(held, cache):
    for i in range(3):
        pair = []
        for seed in PINS:
            key = f'{seed}-{i}'
            truth, v = read(held, key)
            pair.append((truth, design(unpack((cache/key).read_bytes(), v))))
        for j, (truth, x) in enumerate(pair):
            w = solve(truth, x)
            if w is not None:
                print(i, j, w, grade(truth, x, w), grade(*pair[1-j], w), flush=True)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    run(*map(Path, sys.argv[1:]))
