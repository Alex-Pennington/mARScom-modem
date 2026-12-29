"""Joint fixed-weight test. A subset of inputs suffices for a negative bound."""
from pathlib import Path
import sys

import numpy as np
from scipy.optimize import linprog

from block1001 import closest
from cone993 import PINS, encode, flip
from fresh1003 import records
from pairs1002 import load
from thirds999 import design, grade


def inputs(held, cache, fresh):
    for seed in PINS:
        for i in range(3):
            key = f'{seed}-{i}'
            yield key, *load(held,cache,key)
    for key, truth, _, rows in records(fresh):
        yield key,truth,rows


def prove(cases, starts):
    designs = [(key,t,design(rows,starts)) for key,t,rows in cases]
    data = [(key,t,x,2*(1-2*np.array(list(encode(t))))[:,None]*x[:3840])
            for key,t,x in designs]
    n = data[0][2].shape[1]-1
    cuts, paths = [], []
    w = [1]*(n+1)
    for _ in range(80):
        changed = False
        for key,t,x,rel in data:
            gap, bits = closest(rel,630,720,w)
            if gap > 0:
                continue
            diff = np.array(list(encode(flip(t,bits))))-np.array(list(encode(t)))
            vec = (2*diff @ x[:3840]).tolist()
            assert vec[-1] == 0 and sum(a*b for a,b in zip(w,vec,strict=True)) == gap
            if vec not in cuts:
                paths.append((key,bits))
                cuts.append(vec)
                changed = True
        if not changed:
            return 'check', w
        mat = np.array(cuts, dtype=np.int64)
        r = linprog([0]*n+[-1], A_ub=np.column_stack([-mat[:,:n],np.ones(len(mat))]),
                    b_ub=np.zeros(len(mat)), A_eq=[[1]*n+[0]], b_eq=[1],
                    bounds=[(0,None)]*n+[(None,None)])
        assert r.success
        if r.x[-1] <= 1e-8:
            coeff = -r.ineqlin.marginals
            for scale in range(1,100001):
                a = np.rint(scale*coeff).astype(np.int64)
                if min(a) >= 0 and any(a) and max(a @ mat[:,:n]) <= (-1 if r.x[-1] < -1e-8 else 0):
                    totals = [sum(int(k)*int(z) for k,z in zip(a,col,strict=True))
                              for col in mat.T]
                    assert totals[-1] == 0 and max(totals[:-1]) <= 0
                    used = [(int(k),key,bits) for k,(key,bits) in zip(a,paths) if k]
                    print(starts,totals[:-1],sorted({key for k,key,bits in used}),len(used))
                    print('witness',used)
                    return ('strict' if max(totals[:-1]) < 0 else 'nonpositive'), None
            return 'open',None
        z = n*80*r.x[:n]
        a = np.floor(z).astype(int)
        a[np.argsort(a-z)[:n*80-sum(a)]] += 1
        assert min(a) >= 0 and sum(a) == n*80
        w = a.tolist()+[80]
    return 'open',None


def run(held,cache,fresh):
    cases = list(inputs(held,cache,fresh))
    assert len(cases) == 10
    for a in range(639,649):
        starts = (630,a,673,720)
        status,w = prove(cases,starts)
        if w is not None:
            scores = [grade(t,design(rows,starts),w) for _,t,rows in cases]
            print('scores',w,scores)
            status = 'fit' if all(x > 0 and y == z == 0 for x,y,z in scores) else 'open'
        print('result',a,status,flush=True)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    run(*map(Path,sys.argv[1:]))
