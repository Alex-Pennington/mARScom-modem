# SPDX-License-Identifier: GPL-3.0-or-later
"""Propagate gain uncertainty consistently when shrinking the refit.
Contrast the original pooled weight with the half-shrink and history-only
weights on necessary WID 0 guards. Never optimize the fraction.
"""
import numpy as np
from scipy.linalg import cholesky
from attribution550 import operator, covariance
from predictive550 import prior_normal
from history551 import (cases, shortlist, forecast, anchors, history_scale, models,
                        predict_pair, history, TIMINGS, whiten, margin, process_time)
from midpoint551 import gain


def check(z,y,f,prior,side,scale,waves,d,refit):
    # d removes scoring rows, refit indicates an additional training guard.
    C = prior_normal(prior)
    inv = np.linalg.inv(C[:-1,:-1])
    a,b = [],[]
    covs = []
    for w in waves:
        drop = d if refit else 40
        h,train,K,offset,X = operator(z,w,side,f,prior,drop)
        use = (h+z.start)//64!=d
        held,K = h[use],K[use]
        a.append(offset[use]+K@y[train])
        b.append(X[held]@(inv@C[:-1,-1]))
        np.testing.assert_allclose(a[-1],(gain(z,y,f,prior,side,drop,w)*w).sum(1)[held],
                                   atol=1e-8)
        R = covariance(f,np.r_[held,train])
        m = len(held)
        base = R[:m,:m]+X[held]@inv@X[held].conj().T
        mapped = K@X[train]
        cross = K@R[m:,:m]+mapped@inv@X[held].conj().T
        reuse = K@R[m:,m:]@K.conj().T+mapped@inv@mapped.conj().T
        covs.append([base-r*(cross+cross.conj().T)+r*r*reuse for r in (1,.5,0)])
    a,b = np.array(a),np.array(b)
    np.testing.assert_allclose(b,predict_pair(waves,history(z,prior))[:,held],atol=1e-8)
    out = []
    for S in np.mean(covs,axis=0):
        L = cholesky(scale*S,lower=True)
        obs = whiten(L,y[held])
        out.append([margin(obs,whiten(L,pair)) for pair in (a,(a+b)/2,b)])
    return np.array(out)


def run():
    data = {n:(p,h,y) for n,p,h,y in cases()}
    start = process_time()
    checks = [(5471002,2,0,1,12,True),(5471002,3,2,1,13,False),
              (5471002,3,2,1,13,True),(5471002,2,0,1,40,False),
              (5471002,2,0,1,10,True),(5471002,2,0,1,17,True),
              (5481006,3,2,0,23,True),(5481007,1,1,0,30,True)]
    cache = {}
    for n,r,j,s,d,refit in checks:
        p,h,y = data[n]
        if n not in cache:
            group,support,full = shortlist(p,h,y)
            assert support and full.min()>1e-7
            bank,f,rot,prior = forecast(p,h)
            recent,lag = anchors(p,h[0][0][0].lag)[1]
            cache[n] = group,bank,f,rot,prior,history_scale(p,recent,lag,f,prior)
        group,bank,f,rot,prior,scale = cache[n]
        z = bank[TIMINGS.index(j)]
        waves = models(z,[group[0],group[r]])[1]
        gaps = check(z,y[j]*rot,f,prior,s,scale,waves,d,refit)
        print(n,r,j,s,d,refit,'weight x prediction',gaps.round(5).tolist(),
              'CPU',round(process_time()-start,3),flush=True)


if __name__=='__main__':
    run()
