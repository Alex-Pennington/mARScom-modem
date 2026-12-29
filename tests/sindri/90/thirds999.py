"""Test fixed within-block partitions with exact whole-path checks on 990 captures."""
from pathlib import Path
import sys

import numpy as np
from scipy.optimize import linprog

from cone993 import PINS, cheapest, read, unpack
from halves994 import grade


def design(rows, starts=(630, 660, 690, 720)):
    assert starts[0] == 630 and starts[-1] == 720
    x = np.zeros((len(rows), 4*(len(starts)-1)+1), dtype=np.int64)
    x[:, -1] = rows.sum(axis=1)
    for j, (lo, hi) in enumerate(zip(starts, starts[1:])):
        assert lo < hi
        x[2*lo:2*hi, 4*j:4*j+4] = rows[2*lo:2*hi]
        x[2*lo:2*hi, -1] = 0
    assert np.array_equal(x.sum(axis=1), rows.sum(axis=1))
    return x


def pair(held, cache, i, **kwargs):
    for seed in PINS:
        key = f'{seed}-{i}'
        truth, v = read(held, key)
        yield truth, design(unpack((cache/key).read_bytes(), v), **kwargs)


def propose(cuts, unit, paths):
    n = len(cuts[0])-1
    mat = np.array(cuts, dtype=np.int64)
    # Total n inside, unit weights outside. Optimize only over the simplex.
    extremes = n*mat[:, :-1]+mat[:, -1:]
    r = linprog([0]*n+[-1], A_ub=np.column_stack([-extremes,np.ones(len(cuts))]),
                b_ub=np.zeros(len(cuts)), A_eq=[[1]*n+[0]], b_eq=[1],
                bounds=[(0,None)]*n+[(None,None)])
    assert r.success
    if r.x[-1] <= 1e-8:
        for s in range(1,100001):
            a = np.rint(-s*r.ineqlin.marginals).astype(np.int64)
            if min(a) >= 0 and any(a) and max(a @ extremes) <= 0:
                total = [sum(int(k)*int(v) for k,v in zip(a,col,strict=True))
                         for col in mat.T]
                bound = n*max(total[:-1])+total[-1]
                assert bound <= 0
                for k,bits,vec in zip(a,paths,cuts,strict=True):
                    if k:
                        print('rival', k, bits, vec)
                print('certificate', (a > 0).sum(), total, bound)
                return None
        raise ValueError('no integer certificate')
    z = n*unit*r.x[:n]
    w = np.floor(z).astype(int)
    w[np.argsort(w-z)[:n*unit-sum(w)]] += 1
    assert min(w) >= 0 and sum(w) == n*unit
    return w.tolist()+[unit]


def solve(cases, unit=80):
    w = [unit]*cases[0][1].shape[1]
    cuts, paths = [], []
    for _ in range(80):
        for truth, x in cases:
            gap, bits, vec = cheapest(truth, x[:3840], w)
            if gap <= 0:
                if vec in cuts:
                    raise ValueError('rounding limit')
                cuts.append(vec)
                paths.append(bits)
                break
        else:
            return w
        w = propose(cuts, unit, paths)
        if w is None:
            return None
    raise ValueError('iteration limit')


def run(held, cache):
    for i in range(3):
        target, control = pair(held, cache, i)
        print(i, 'equal', grade(*target,[1]*13), grade(*control,[1]*13), flush=True)
        w = solve([target])
        if w is not None:
            check = grade(*control,w)
            print('individual', w, grade(*target,w), check, flush=True)
            if check[0] <= 0:
                w = solve([target,control])
                if w is not None:
                    print('joint', w, grade(*target,w), grade(*control,w), flush=True)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    run(*map(Path, sys.argv[1:]))
