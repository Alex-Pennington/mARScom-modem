# SPDX-License-Identifier: GPL-3.0-or-later
"""Estimate one phase, drift and relative delay from previous agreements.
The fixed three-word rule uses no target samples or reference payload.
Joint whitening of guarded earlier samples precedes variable projection.
"""
import numpy as np
from scipy.linalg import cholesky
from scipy.optimize import least_squares
from time import process_time
from unittest.mock import patch
from alignment549 import BAND, read, shifted, trace, passes, root, grid
from forecast550 import previous
from kernel547 import features,times
from tangent552 import pulse_pair, CUT
from midpoint551 import cases, anchors, models, shortlist, history_scale, TIMINGS, whiten
from attribution550 import covariance


def measurements(p, lag, f, n=3, weighted=True, degree=2):
    tau=trace(p.seed,None)
    carrier=read(p.seed).frequency
    rows=[]
    for i in range(p.block-n,p.block):
        if i<0:
            raise ValueError("not enough history")
        words=passes(p.seed,i,root,'stock')
        if len(set(words))!=1:
            raise ValueError("earlier disagreement")
        z=grid(p.seed,i,root,'stock')
        k=np.arange(z.y.shape[1])+z.start
        h=np.flatnonzero((k>=128)&(k<2432))
        # Noise and model share the receiver's original carrier frame.
        L=cholesky(covariance(carrier,h),lower=True) if weighted else None
        v=np.polynomial.legendre.legvander(times(z)[h],degree)
        def make(z,word,i,idx,v,L):
            fn=pulse_pair(p,z,[word],1,0.,lag)
            def white(a):
                return whiten(L,a) if L is not None else a
            obs=white(z.y[1,idx])
            def design(ph,d,deriv=False,drift=0.):
                a=fn(ph+tau[i]-tau[p.block],d,deriv,drift)[0,idx]
                def matrix(a):
                    X=(a[:,:,None]*v[:,None,:]).reshape(len(idx),-1)
                    return white(X.T).T
                if not deriv:
                    return matrix(a)
                b=-a.copy()
                b[:,0]=0
                return matrix(a),matrix(b)
            def prof(ph,d,drift=0.):
                X=design(ph,d,drift=drift)
                b,_,rank,_=np.linalg.lstsq(X,obs,rcond=CUT)
                assert rank==X.shape[1]
                e=obs-X@b
                return e
            return prof
        rows.append((i-p.block,make(z,words[0],i,h,v,L)))
    return rows


def fit(rows,init,lag):
    # Time origin is the target block. Phase varies linearly with block index.
    def residual(params):
        ph,slope,d=params
        r=np.concatenate([fn(ph+slope*k,d) for k,fn in rows])
        return np.r_[r.real,r.imag]
    sol=least_squares(residual,init,bounds=([-4,-3,lag-2],[4,3,lag+2]),
                      ftol=1e-8,xtol=1e-8,gtol=1e-7,max_nfev=45)
    assert sol.success and np.all(sol.active_mask==0)
    return sol.x,np.dot(sol.fun,sol.fun),sol.nfev


def estimate(p,h):
    lag=h[0][0][0].lag
    past=anchors(p,lag)
    slope=past[1,0]-past[0,0]
    init=[past[1,0]+slope,slope,past[1,1]]
    rows=measurements(p,lag,h[2])
    # One locked estimator. Two-point extrapolation and unweighted
    # profile are diagnostics, not alternate choices.
    result=fit(rows,init,lag)
    first=fit(rows[:2],init,lag)
    unweighted=fit(measurements(p,lag,h[2],weighted=False),init,lag)
    print(p.seed,'old phase/slope/lag',np.round(init,6),
          'weighted 3',result[0].round(6),'weighted 2 oldest',first[0].round(6),
          'unweighted 3',unweighted[0].round(6),
          'last anchor costs',
          [round(np.linalg.norm(rows[-1][1](v[0]-v[1],v[2]))**2,6) for v in (np.array(init),first[0],result[0],unweighted[0])],
          'iterations',result[2],first[2],unweighted[2],flush=True)
    return result[0]


def build(p,h,params):
    ph,slope,lag=params
    f,rot=h[2:4]
    carrier=read(p.seed).frequency
    bank=[shifted(p.z,BAND,carrier,lag,ph+j-1) for j in TIMINGS]
    def earlier(z,b,c,d,s):
        return shifted(z,b,c,d,s+ph-slope)
    with patch('kernel547.shifted',earlier):
        prior=previous(p,bank[0],f)
    return bank,f,rot,prior,history_scale(p,ph-slope,lag,f,prior)


def run():
    seen=set()
    for n,p,h,y in cases():
        if p.seed in seen or n==5472003:
            continue
        seen.add(p.seed)
        t=process_time()
        estimate(p,h)
        print('CPU',round(process_time()-t,3),flush=True)


if __name__=='__main__':
    run()
