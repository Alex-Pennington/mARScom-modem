# SPDX-License-Identifier: GPL-3.0-or-later
"""Necessary condition for truth to lead under any fixed nonnegative finger weights."""
from itertools import combinations
from math import fsum
from scipy.optimize import linprog
from energy604bb import Path,sys,np,energy,data,masks,digits,winner


def rivals(corr,used,words,t):
    # Only the offline grader constructs near-truth competitors.
    pool = list(words)+[winner(energy(corr,m)) for m in masks(used)]
    for n in (1,2):
        for ix in combinations(range(40),n):
            v = t.copy()
            v[list(ix)] ^= 1
            pool.append(v)
    distinct = np.unique(np.array(pool),axis=0)
    return distinct[(distinct!=t).any(1)]


def score(corr,rows):
    power = np.abs(corr)**2
    return power[np.arange(40),:,digits(rows)].sum(axis=1)


def solve(d):
    # Minimize maximum rival advantage over the simplex of finger weights.
    n,k = d.shape
    def simplex(mat):
        a,b = mat.shape
        lp = linprog([0]*b+[1],A_ub=np.column_stack((mat,-np.ones(a))),
                     b_ub=np.zeros(a),A_eq=[[1]*b+[0]],b_eq=[1],
                     bounds=[(0,None)]*b+[(None,None)],method='highs')
        if not lp.success:
            raise RuntimeError(lp.message)
        x = np.maximum(lp.x[:-1],0.)
        return x/x.sum()
    weights = simplex(d)
    mix = simplex(-d.T)
    hi = (d@weights).max()
    lo = (mix@d).min()
    assert abs(hi-lo)<1e-7 and np.all(mix>=0) and np.all(weights>=0)
    return mix,weights,lo,hi


def direct(corr,row):
    symbols = digits(row[None])[0]
    return np.array([fsum(corr[i,o,d].real**2+corr[i,o,d].imag**2
                          for i,d in enumerate(symbols)) for o in range(corr.shape[1])])


def check(corr,used,words,t):
    pool = rivals(corr,used,words,t)
    ref = direct(corr,t)
    assert min(ref)>0
    d = score(corr,pool)/ref-1
    mix,w,lo,hi = solve(d)
    # Reconstruct the lower witness directly on complex samples. Scaling
    # each column by its positive truth energy preserves attainable signs.
    ids = np.flatnonzero(mix)
    check = sum(mix[k]*direct(corr,pool[k]) for k in ids)/ref-1
    np.testing.assert_allclose(check,mix@d,rtol=1e-10,atol=1e-12)
    assert abs(check.min()-lo)<1e-10
    return len(pool),len(ids),lo,hi,int((d.min(axis=1)>1e-8).sum())


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    for seed,j,*args in data(Path(sys.argv[1])):
        print(seed,j,*check(*args),flush=True)
