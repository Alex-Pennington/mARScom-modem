"""Extend 996 with new paths only where the midpoint set is insufficient."""
from pathlib import Path
import sys

import numpy as np

from move996 import cheapest, encode, exclude, flip, linprog, pool, read, unpack
from halves994 import grade


def design(rows, j):
    x = np.zeros((len(rows),9), dtype=np.int64)
    x[:,8] = rows.sum(axis=1)
    x[1260:1440,8] = 0
    x[1260:2*j,:4] = rows[1260:2*j]
    x[2*j:1440,4:8] = rows[2*j:1440]
    return x


def propose(c):
    mat = 8*c[:,:8]+c[:,8:9]
    r = linprog([0]*8+[-1], A_ub=np.column_stack([-mat,np.ones(len(c))]),
                b_ub=np.zeros(len(c)), A_eq=[[1]*8+[0]], b_eq=[1],
                bounds=[(0,None)]*8+[(None,None)])
    assert r.success
    if r.x[-1] <= 1e-8:
        return None
    z = r.x[:8]*800
    w = np.floor(z).astype(int)
    w[np.argsort(w-z)[:800-sum(w)]] += 1
    assert sum(w) == 800 and min(w) >= 0
    return w.tolist()+[100]


def run(held, cache, i):
    def load(seed):
        key = f'{seed}-{i}'
        ref, v = read(held, key)
        return ref, unpack((cache/key).read_bytes(), v)
    truth, rows = load(9680101)
    control, exact = load(9680102)
    cuts = pool(truth, rows[:3840])
    pending = {j for j in range(631,720) if not exclude(cuts[j-631])}
    assert len(pending) == (58,55)[i]
    fits = []
    coded = np.array(list(encode(truth)))
    for j in sorted(pending, key=lambda k: abs(k-675)):
        x = design(rows,j)
        for _ in range(20):
            c = cuts[j-631]
            if exclude(c):
                pending.remove(j)
                break
            w = propose(c)
            if w is None:
                break
            gap, bits, vec = cheapest(truth, x[:3840], w)
            if gap > 0:
                print(i, j, w, grade(truth,x,w), grade(control,design(exact,j),w),flush=True)
                fits.append(j)
                pending.remove(j)
                break
            if np.any(np.all(c == vec, axis=1)):
                break
            diff = np.array(list(encode(flip(truth,bits))))-coded
            d = (2*diff[:,None]*rows[:3840]).reshape(1920,2,4).sum(axis=1)
            left = d[630:720].cumsum(axis=0)
            outside = d[:630].sum()+d[720:].sum()
            more = np.column_stack([left[:-1], left[-1]-left[:-1], np.full(89,outside)])
            assert more[j-631].tolist() == vec
            cuts = np.concatenate([cuts, more[:,None,:]],axis=1)
    left = sorted(j for j in pending if not exclude(cuts[j-631]))
    print('final',i,cuts.shape,89-len(left)-len(fits),fits,left,flush=True)
    return cuts, left


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    for i in (0,1):
        run(*map(Path,sys.argv[1:]),i)
