# SPDX-License-Identifier: GPL-3.0-or-later
"""Oracle representation check on the seven-bit nested failure.
Keep the original matched half covariance. No target samples for admission.
"""
import numpy as np
from seven551 import (cases,shortlist,inputs,forecast,anchors,history_scale,
                     TIMINGS,models,replay,replace,prior_normal,operator,covariance,
                     cholesky,whiten,dissect)


def run():
    p,h,y = next((p,h,y) for n,p,h,y in cases() if n==5471002)
    group,support,full = shortlist(p,h,y)
    pool = inputs(p,h,y)[0]
    assert support and full.min()>1e-7 and len(pool)==689
    w = int(pool[280])
    assert w not in group and (w^group[0]).bit_count()==7
    bank,f,rot,prior = forecast(p,h)
    recent,lag = anchors(p,h[0][0][0].lag)[1]
    scale = history_scale(p,recent,lag,f,prior)
    z = bank[TIMINGS.index(0)]
    waves = models(z,[group[0],w])[1]
    exact = replay(replace(p,before=group[0],after=w))[3][1:,0]*rot
    C = prior_normal(prior)
    inv = np.linalg.inv(C[:-1,:-1])
    designs,covs,own,hist = [],[],[],[]
    for wave,target in zip(waves,exact):
        idx,tr,K,off,X = operator(z,wave,1,f,prior,10)
        own.append(off+K@target[tr])
        hist.append(X[idx]@(inv@C[:-1,-1]))
        designs.append(X[idx])
        D = np.column_stack([np.eye(len(idx)),-.5*K])
        M = np.r_[idx,tr]
        B = D@X[M]
        covs.append(D@covariance(f,M)@D.conj().T+B@inv@B.conj().T)
    L = cholesky(scale*np.mean(covs,axis=0),lower=True)
    clean = whiten(L,exact[:,idx])
    obs = whiten(L,(y[0]*rot)[idx])
    bases = np.stack([whiten(L,X.T).T for X in designs])
    def project(A,t):
        beta,_,rank,_ = np.linalg.lstsq(A,t,rcond=1e-10)
        print('rank',rank,flush=True)
        return A@beta
    separate = np.stack([project(A,t) for A,t in zip(bases,clean)])
    joint = project(np.vstack(bases),clean.ravel()).reshape(clean.shape)
    guarded = whiten(L,np.stack(own))
    past = whiten(L,np.stack(hist))
    np.testing.assert_allclose(dissect(obs,clean,clean)[0],.72770,atol=1e-5)
    for label,fit in [('free',separate),('joint',joint),('own',guarded),
                      ('history',past),('half own',(guarded+past)/2)]:
        print(label,'error',(abs(fit-clean)**2).sum(1).round(5),
              'margin',dissect(obs,fit,clean).round(5),flush=True)


if __name__=='__main__':
    run()
