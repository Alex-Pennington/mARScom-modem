# SPDX-License-Identifier: GPL-3.0-or-later
"""Is the off-shortlist failure intrinsic to the scored evidence?
Check the fixed seven-bit challenger, using clean waveforms only as labels.
"""
from dataclasses import replace
import numpy as np
from scipy.linalg import cholesky
from beyond551 import inputs, encode
from margin549 import replay
from midpoint551 import dissect
from matched551 import (cases, shortlist, forecast, anchors, history_scale, models,
                        TIMINGS, process_time, prior_normal, covariance, operator, whiten)


def run():
    p,h,y = next((p,h,y) for n,p,h,y in cases() if n==5471002)
    group,support,full = shortlist(p,h,y)
    assert support and full.min()>1e-7
    pool,_,old,_ = inputs(p,h,y)
    idx = np.flatnonzero(~np.isin(pool,group))
    q = old[TIMINGS.index(0),:,1].mean(0)
    q[12] = 0
    i = idx[q[np.arange(40),encode(pool[idx])].sum(1).argmax()]
    assert len(pool)==689 and i==280
    words = [group[0],int(pool[i])]
    assert (words[0]^words[1]).bit_count()==7
    bank,f,rot,prior = forecast(p,h)
    recent,lag = anchors(p,h[0][0][0].lag)[1]
    scale = history_scale(p,recent,lag,f,prior)
    z = bank[TIMINGS.index(0)]
    waves = models(z,words)[1]
    g = replay(replace(p,before=words[0],after=words[1]))[3]
    np.testing.assert_allclose(g[0],g[1],rtol=0,atol=1e-8)
    exact = g[1:,0]*rot
    obs = y[0]*rot
    C = prior_normal(prior)
    inv = np.linalg.inv(C[:-1,:-1])
    start = process_time()
    for drop in (40,10):
        pairs,covs = [],[]
        for w in waves:
            h,tr,K,off,X = operator(z,w,1,f,prior,drop)
            hist = X[h]@(inv@C[:-1,-1])
            pairs.append(.5*(hist+off+np.stack([obs[tr],exact[0,tr]])@K.T))
            M = np.r_[h,tr]
            D = np.column_stack([np.eye(len(h)),-.5*K])
            B = D@X[M]
            covs.append(D@covariance(f,M)@D.conj().T+B@inv@B.conj().T)
        S = scale*np.mean(covs,axis=0)
        for omit in ([40,10,12] if drop==40 else [10]):
            use = (h+z.start)//64!=omit
            L = cholesky(S[np.ix_(use,use)],lower=True)
            clean = whiten(L,exact[:,h[use]])
            noisy = whiten(L,obs[h[use]])
            for k in (0,1):
                pair = whiten(L,np.stack(pairs)[:,k,use])
                vals = dissect(noisy,pair,clean)
                if k==0 and omit!=12:
                    expected = 3.23399 if omit==40 else (-2.125639 if drop==40 else -2.183104)
                    np.testing.assert_allclose(vals[0],expected,atol=1e-5)
                print('training drop',drop,'score drop',omit,'clean train',bool(k),
                      vals.round(5),'clean score',dissect(clean[0],pair,clean).round(5),
                      'CPU',round(process_time()-start,3),flush=True)


if __name__=='__main__':
    run()
