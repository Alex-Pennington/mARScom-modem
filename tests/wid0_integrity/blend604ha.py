# SPDX-License-Identifier: GPL-3.0-or-later
"""Can a shared channel estimate separate truth from every other list entry?"""
from scipy.optimize import linprog
from common604gz import h,np,lists,ARMS,replay,distance,PANEL


def simplex(w):
    w=np.asarray(w,dtype=float)
    if not np.isfinite(w).all() or w.min()<-1e-8 or abs(w.sum()-1)>1e-7:
        raise ValueError('invalid simplex weights')
    w=np.maximum(w,0.)
    return w/w.sum()


def bound(matrix):
    # Maximize the smallest row margin. One column per candidate fit.
    rows,cols=matrix.shape
    result=linprog(np.r_[np.zeros(cols),-1.],
                   A_ub=np.column_stack((-matrix,np.ones(rows))),b_ub=np.zeros(rows),
                   A_eq=np.array([np.r_[np.ones(cols),0.]]),b_eq=[1.],
                   bounds=[(0,None)]*cols+[(None,None)],method='highs-ds')
    if not result.success:
        raise ValueError(result.message)
    w=simplex(result.x[:-1])
    rival=simplex(-result.ineqlin.marginals)
    lo=(matrix@w).min()
    hi=(rival@matrix).max()
    assert -1e-8<=hi-lo<=1e-6
    return w,rival,float(lo),float(hi)


def matrix_for(target,words,z,used):
    if words[0]!=target or len(set(words))!=len(words):
        raise ValueError('expected reference first and distinct labels')
    obs=np.stack([z[np.arange(40),:,h.labels(w)] for w in words])
    fits=h.weights()@obs
    delta=obs[:1]-obs[1:]
    mask=used.astype(bool)
    return 2*(delta[:,mask]@fits[:,mask].conj().T).real


def direct(target,words,z,used,w):
    # Fit once to the mixed observations, then score every word directly.
    obs=[z[np.arange(40),:,h.labels(word)] for word in words]
    gain=h.weights()@sum(a*x for a,x in zip(w,obs,strict=True))
    scores=np.array([(used*(2*(x*gain.conj()).real-abs(gain)**2)).sum() for x in obs])
    return scores[0]-scores[1:]


def problem(target,c,frames,used):
    words=[target]+sorted(set(c)-{target})
    matrix=np.vstack([matrix_for(target,words,z,used) for z in frames])
    return words,matrix


def verify(w,words,frames,used,matrix):
    values=np.concatenate([direct(words[0],words,z,used,w) for z in frames])
    np.testing.assert_allclose(values,matrix@w,atol=1e-8,rtol=0)


EXPECTED={4801458:((70.585005,70.585005),(80.456046,80.456046),(113.105086,113.105086)),
          4900523:((785.496237,496.453193),(902.937333,902.937333),(800.352065,800.352065))}


def overlap(words,w):
    labels=np.stack([h.labels(x) for x in words])
    matches=labels==labels[0]
    # Weight on exactly the same indexed correlations, prior to channel fitting.
    return matches.sum(axis=1),w@matches


def evaluate(seed,r,a):
    t,_,_,corr,used,raw=r
    frames=[corr,raw]
    for arm,c in zip(ARMS,lists(a)):
        if len(c)==1:
            assert set(c)=={t}
            print(seed,arm,'sole correct')
            continue
        words,M=problem(t,c,frames,used)
        print(seed,arm,'rivals',len(words)-1)
        for label,w in [('uniform',np.ones(len(c))),('votes',np.array([c[x] for x in words]))]:
            w=w/w.sum()
            verify(w,words,frames,used,M)
            margins=(M@w).reshape(2,-1)
            print(label,'low',margins.min(axis=1).round(4).tolist(),
                  'nonwins',(margins<=1e-8).sum(axis=1).tolist())
        for omit in (0,1):
            w,v,lo,hi=bound(M[:,omit:])
            weights=np.r_[np.zeros(omit),w]
            verify(weights,words,frames,used,M)
            assert abs((M@weights).min()-lo)<1e-8
            assert abs(EXPECTED[seed][ARMS.index(arm)][omit]-lo)<1e-6
            if omit:
                assert weights[0]==0.
                count,share=overlap(words,weights)
                print('shared label counts and weights',
                      [(int(n),round(float(p),6)) for n,p in zip(count,weights) if p>1e-8],
                      'mean share',round(float(share.mean()),6),
                      'positions with weight',int((share>1e-8).sum()))
            print('omit truth',omit,'lower and upper',round(lo,6),round(hi,6),
                  'donors',int((w>1e-8).sum()),'truth weight',round(weights[0],6),
                  'rival rows',int((v>1e-8).sum()))


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    replay(evaluate)
