# SPDX-License-Identifier: GPL-3.0-or-later
"""Compare a phase-independent bit metric with the original four-way energy."""
from source604ax import np,Path,sys,TARGETS,measure,union,digits
from list514 import paths


def masks(used):
    center = np.zeros_like(used)
    center[:,used.shape[1]//2] = True
    return center,union(used),np.ones_like(used)


def energy(corr,mask):
    assert corr.shape==(*mask.shape,4) and mask.shape[0]==40
    q = np.sum(np.abs(corr)**2*mask[:,:,None],axis=1)
    assert np.isfinite(q).all() and q.max()>0
    return q


def winner(q):
    pool,_,scores = paths(q,width=2)
    top = np.argsort(-scores)[:2]
    assert scores[top[0]]-scores[top[1]]>1e-10*q.max()
    return pool[top[0]]


def raw(q,word):
    return q[np.arange(40),digits(word[None])[0]].sum()


def data(folder):
    for seed,j in TARGETS.items():
        with np.load(folder/f'{seed}.npz',allow_pickle=False) as f:
            corr,used,words,truth = (f[k] for k in ('corr','used','words','target'))
        measure(corr,used,words,truth)
        yield seed,j,corr,used,words,truth


def report(folder):
    for seed,j,corr,used,words,t in data(folder):
        stock = words[-1]
        print(seed,j,'stock',int((stock!=t).sum()))
        for mask in masks(used):
            q = energy(corr,mask)
            w = winner(q)
            ref = raw(q,t)
            print(int(mask[0].sum()),int((w!=t).sum()),
                  *(round(float((ref-raw(q,v))/ref),7) for v in [w,stock]))


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    report(Path(sys.argv[1]))
