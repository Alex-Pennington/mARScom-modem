# SPDX-License-Identifier: GPL-3.0-or-later
"""Test the untuned half-shrink with its own pooled covariance.
One failed deletion is sufficient. A pass is only a shortlist diagnostic.
"""
import numpy as np
from scipy.linalg import cho_factor, cho_solve
from matched551 import (cases, shortlist, forecast, anchors, history_scale, models,
                        TIMINGS, check, process_time, prior_normal, covariance,
                        operator)
from predictive550 import masks


def half(z,y,f,prior,side,scale,waves):
    C = prior_normal(prior)
    inv = np.linalg.inv(C[:-1,:-1])
    S = []
    residuals = []
    for wave in waves:
        h,train,K,offset,X = operator(z,wave,side,f,prior,40)
        R = covariance(f,np.r_[h,train])
        A = X[h]-.5*K@X[train]
        D = np.column_stack([np.eye(len(h)),-.5*K])
        S.append(D@R@D.conj().T+A@inv@A.conj().T)
        residuals.append(y[h]-.5*(offset+K@y[train]+X[h]@(inv@C[:-1,-1])))
    L = cho_factor(scale*np.mean(S,axis=0),lower=True)
    P = cho_solve(L,np.eye(len(h)))
    residuals = np.stack(residuals,axis=1)
    v = P@residuals
    cost = (residuals.conj()*v).sum(0).real
    digits = masks(z,side)[0][h]
    out = []
    for d in range(41):
        k = np.flatnonzero(digits==d)
        reduced = cost.copy()
        if len(k):
            u = np.linalg.solve(P[np.ix_(k,k)],v[k])
            reduced -= (u*v[k].conj()).sum(0).real
        out.append(reduced[1]-reduced[0])
    return np.array(out)


def run():
    data = {n:(p,h,y) for n,p,h,y in cases()}
    cache = {}
    start = process_time()
    for n,r,s in [(5481005,2,0),(5471002,2,1),(5481005,3,0),(5481005,3,1),
                  (5471002,3,1),(5481006,3,0),(5481007,1,0)]:
        p,h,y = data[n]
        if n not in cache:
            group,support,full = shortlist(p,h,y)
            assert support and full.min()>1e-7
            bank,f,rot,prior = forecast(p,h)
            recent,lag = anchors(p,h[0][0][0].lag)[1]
            cache[n] = group,bank,f,rot,prior,history_scale(p,recent,lag,f,prior)
        group,bank,f,rot,prior,scale = cache[n]
        for j in (0,1,2):
            z = bank[TIMINGS.index(j)]
            waves = models(z,[group[0],group[r]])[1]
            result = half(z,y[j]*rot,f,prior,s,scale,waves)
            d = int(result.argmin())
            print(n,r,j,s,'intact worst drop failures',round(result[-1],6),
                  round(result[d],6),d,int((result<=1e-7).sum()),
                  'CPU',round(process_time()-start,3),flush=True)
            if result[d]<=1e-7:
                for refit in (False,True):
                    direct = check(z,y[j]*rot,f,prior,s,scale,waves,d,refit)
                    if not refit:
                        np.testing.assert_allclose(result[d],direct[1,1],atol=1e-7)
                    print('direct',refit,direct.round(6).tolist(),flush=True)
                return


if __name__=='__main__':
    run()
