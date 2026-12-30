# SPDX-License-Identifier: GPL-3.0-or-later
"""Test separate weight feasibility against blind per-finger path lists."""
from static604bc import Path,sys,np,data,energy,masks,rivals,direct,score,solve
from list514 import paths


def blind(corr,used):
    pool = []
    for row in [*np.eye(used.shape[1],dtype=bool),*(m[0] for m in masks(used)[1:])]:
        q = energy(corr,np.broadcast_to(row,used.shape))
        words,_,_ = paths(q,width=2)
        assert words.shape==(128,40)
        pool.append(words)
    return np.unique(np.vstack(pool),axis=0)


def library(corr,used,words,t):
    prior = rivals(corr,used,words,t)
    extra = blind(corr,used)
    correct = np.all(extra==t,axis=1)
    pool = np.unique(np.vstack((prior,extra[~correct])),axis=0)
    return pool,int(correct.sum()),len(pool)-len(prior)


def certify(corr,pool,t):
    ref = direct(corr,t)
    assert ref.min()>0
    d = score(corr,pool)/ref-1
    mix,w,lo,hi = solve(d)
    counts = np.rint(mix*1e7).astype(int)
    ix = np.flatnonzero(counts)
    witness = sum(counts[k]*direct(corr,pool[k]) for k in ix)/counts.sum()/ref-1
    lower = float(witness.min())
    assert abs(lower-lo)<1e-5 and lower<=hi+1e-10
    assert abs(w.sum()-1)<1e-10 and np.min(w)>=0
    assert not np.any((pool==t).all(axis=1))
    return lower,float(hi),len(ix)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    for seed,j,corr,used,words,t in data(Path(sys.argv[1])):
        pool,covered,added = library(corr,used,words,t)
        print(seed,j,covered,added,len(pool),*certify(corr,pool,t),flush=True)
