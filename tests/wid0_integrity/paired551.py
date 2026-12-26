# SPDX-License-Identifier: GPL-3.0-or-later
"""Compare matched half-shrink to the original joint fit at the binding
controls. Four disjoint training innovations per control and independent
real scoring noise. Freeze list and lock. This cannot certify delivery.
"""
from dataclasses import replace
import numpy as np
from scipy.linalg import cho_factor, cho_solve
from scipy.special import ndtr
from covariance546 import response, real, adjoint
from margin549 import generate, sample, impulse, replay
from matched551 import (cases, shortlist, forecast, anchors, history_scale, models,
                        TIMINGS, process_time, prior_normal, covariance, operator)


def run():
    data = {n:(p,h,y) for n,p,h,y in cases()}
    start = process_time()
    for n,r,j,s,d,first in [(5471002,2,1,1,12,5511101),(5481005,2,0,0,2,5511111)]:
        p,h,y = data[n]
        group,support,full = shortlist(p,h,y)
        assert support and full.min()>1e-7
        bank,f,rot,prior = forecast(p,h)
        recent,lag = anchors(p,h[0][0][0].lag)[1]
        scale = history_scale(p,recent,lag,f,prior)
        z = bank[TIMINGS.index(j)]
        words = [group[0],group[r]]
        waves = models(z,words)[1]
        _,_,sd,g,carrier,coords = replay(replace(p,before=words[0],after=words[1]))
        np.testing.assert_allclose(g[0],g[1],rtol=0,atol=1e-8)
        clean = g[1:,j]*rot
        if n==5471002:
            sd *= 10**.1
        t = coords[j]
        unit,filtered = generate(range(first,first+8))
        noise = sd*np.stack([sample(u,carrier,t)*rot for u in filtered])
        kernel,undo,T = response(impulse(),t[0],carrier,len(rot))
        np.testing.assert_allclose(T,t,rtol=0,atol=1e-9)
        C = prior_normal(prior)
        inv = np.linalg.inv(C[:-1,:-1])
        systems = []
        for w in waves:
            # Score deletion, retain intact gain training.
            h0,tr,K,off,X = operator(z,w,s,f,prior,40)
            keep = (h0+z.start)//64!=d
            held = h0[keep]
            systems.append((tr,K[keep],off[keep],X))
        rates = []
        for amount in (1.,.5):
            preds,covs = [],[]
            for tr,K,off,X in systems:
                b = X[held]@(inv@C[:-1,-1])
                rows = np.vstack([(clean[:,None,tr]+noise[None,:4,tr]).reshape(8,-1),
                                  (y[j]*rot)[tr]])
                preds.append(amount*(rows@K.T+off)+(1-amount)*b)
                D = np.column_stack([np.eye(len(held)),-amount*K])
                M = np.r_[held,tr]
                B = D@X[M]
                covs.append(D@covariance(f,M)@D.conj().T+B@inv@B.conj().T)
            ch = cho_factor(scale*np.mean(covs,axis=0),lower=True)
            a,b = preds
            v = cho_solve(ch,(a-b).T).T
            mid = (a+b)/2
            orig = 2*np.vdot(v[-1],(y[j]*rot)[held]-mid[-1]).real
            ref = {5471002:(-8.240262,.630953),5481005:(11.806908,.062701)}
            np.testing.assert_allclose(orig,ref[n][int(amount==.5)],atol=1e-6)
            risks = []
            for i in range(8):
                x = clean[i//4,held]
                mean = np.vdot(v[i],x-mid[i]).real
                slope = adjoint(real(v[i],(undo/rot)[held]),held,T,kernel,unit.shape[1])
                k = i%4+4
                test = x+noise[k,held]
                diff = test-np.stack((a[i],b[i]))
                costs = (diff.conj()*cho_solve(ch,diff.T).T).sum(1).real
                np.testing.assert_allclose(costs[1]-costs[0],
                    2*(mean+sd*unit[k]@slope),atol=1e-7,rtol=1e-8)
                risks.append(ndtr((-1 if i<4 else 1)*mean/(sd*np.linalg.norm(slope))))
            rates.append(np.reshape(risks,(2,4)))
        a,b = rates
        print(n,'refit and matched half risk',a.mean(1).round(8),b.mean(1).round(8),
              'lower in',(b<a).sum(1),'CPU',round(process_time()-start,3),flush=True)


if __name__=='__main__':
    run()
