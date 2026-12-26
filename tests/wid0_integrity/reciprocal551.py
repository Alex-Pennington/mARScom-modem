# SPDX-License-Identifier: GPL-3.0-or-later
"""Does the history forecast separate both transmissions or favor one?
Freeze lock, pair, masks and covariance. Refit the comparator under both
transmissions and integrate the independent score noise in real coordinates.
No new candidate generation, acquisition or EOM trials.
"""
from time import process_time
import numpy as np
from scipy.linalg import cho_solve
from scipy.special import ndtr
from covariance546 import response, real, adjoint
from attribution550 import operator
from margin549 import generate, sample, impulse
from midpoint551 import probes, shared, predict_pair, whiten, margin
from blend551 import history

START = {5471002:5511001,5481006:5511011,5481007:5511021}


def run():
    for n,drop,z,y,waves,f,prior,side,scale,exact,info in probes():
        if n==5471002 and drop not in (40,12):
            continue
        start = process_time()
        held,g,L = shared(z,y,waves,f,prior,side,scale,drop)
        rot,sd,carrier,t = info
        unit,filtered = generate(range(START[n],START[n]+8))
        noise = sd*np.stack([sample(u,carrier,t)*rot for u in filtered])
        kernel,undo,T = response(impulse(),t[0],carrier,len(y))
        np.testing.assert_allclose(T,t,atol=1e-9,rtol=0)
        fitted = []
        for w,trajectory in zip(waves,g):
            h,fit,K,offset,_ = operator(z,w,side,f,prior,drop)
            np.testing.assert_array_equal(h,held)
            np.testing.assert_allclose(K@y[fit]+offset,(w*trajectory).sum(1)[h],atol=1e-8)
            both = exact[:,None,fit]+noise[None,:4,fit]
            fitted.append(both@K.T+offset)
        common = predict_pair(waves,history(z,prior))[:,held]
        ideal = exact[:,held]
        def stats(pair):
            # Both signed distances refer to the same decision boundary.
            v = cho_solve((L,True),pair[0]-pair[1])
            half = ((ideal-pair.mean(0))*v.conj()).sum(1).real
            a = real(v,(undo/rot)[held])
            slope = adjoint(a,held,T,kernel,unit.shape[1])
            sigma = sd*np.linalg.norm(slope)
            projected = sd*(unit[4:]@slope)
            wp = whiten(L,pair)
            for k in (0,1):
                obs = whiten(L,ideal[k]+noise[4:,held])
                costs = np.sum(abs(obs[:,None]-wp)**2,axis=2)
                np.testing.assert_allclose(costs[:,1]-costs[:,0],
                                           2*(half[k]+projected),atol=1e-7,rtol=1e-8)
            return half*np.array([1,-1])/sigma
        template = stats(ideal)
        forecast = stats(common)
        # Matched noise in A and B training. Evaluate each with its own fit.
        refit = np.array([[stats(np.stack(fitted)[:,k,i])[k]
                           for k in (0,1)] for i in range(4)])
        print(n,drop,'exact SD',template.round(5),'history SD',forecast.round(5),
              'refit SD',refit.round(4).tolist(),
              'history/refit mean risk',ndtr(-forecast).round(7),
              ndtr(-refit).mean(0).round(7),'CPU',round(process_time()-start,3),flush=True)


if __name__=='__main__':
    run()
