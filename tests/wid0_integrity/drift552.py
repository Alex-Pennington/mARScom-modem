# SPDX-License-Identifier: GPL-3.0-or-later
"""Receiver-only affine clock fit on three previous agreed words.
A fixed model with common lag and within-word drift, no target samples.
"""
from copy import copy
from time import process_time
from unittest.mock import patch
import numpy as np
from scipy.optimize import least_squares
from scipy.interpolate import CubicSpline
from alignment549 import BAND, read, anchors
from phase537 import pulse,chips,shifted
from kernel547 import times,previous
from clock552 import measurements,fit
from midpoint551 import cases,shortlist,models,TIMINGS,history_scale


def estimate_drift(p,h):
    lag=h[0][0][0].lag
    a=anchors(p,lag)
    slope=a[1,0]-a[0,0]
    init=[a[1,0]+slope,slope,a[1,1]]
    rows=measurements(p,lag,h[2])
    base,_,_=fit(rows,init,lag)
    def solve(records):
        def residual(v):
            ph,s,d,drift=v
            r=np.concatenate([fn(ph+s*k,d,drift) for k,fn in records])
            return np.r_[r.real,r.imag]
        sol=least_squares(residual,np.r_[base,0.],
                          bounds=([-4,-3,lag-2,-1],[4,3,lag+2,1]),
                          ftol=1e-8,xtol=1e-8,gtol=1e-7,max_nfev=45)
        assert sol.success and np.all(sol.active_mask==0)
        return sol.x,np.dot(sol.fun,sol.fun),sol.nfev
    v,c,k=solve(rows)
    old,_,_=solve(rows[:2])
    a=rows[-1][1]
    last=[np.linalg.norm(a(x[0]-x[1],x[2],x[3]))**2 for x in (old,v,np.r_[base,0.])]
    print(p.seed,'affine clock',v.round(7),'oldest two',old.round(7),
          'last anchor error',np.round(last,4),'iterations',k,flush=True)
    return v


def warped(z,band,carrier,lag,phase,drift):
    # Same per-digit finite support as rank535.translate.
    out=copy(z)
    out.lag=lag
    out.bank=np.zeros_like(z.bank)
    h,peak=pulse(band,carrier)
    coord=2*(z.start+np.arange(z.y.shape[1]))+peak+phase+drift*times(z)/2
    for i,group in enumerate(chips()):
        for j,seq in enumerate(group):
            tx=np.zeros(125,complex)
            tx[::4]=seq
            v=np.convolve(tx,h)
            sp=CubicSpline(np.arange(len(v)),v,extrapolate=False)
            for path in (0,1):
                u=coord-128*i-path*lag
                keep=(u>=0)&(u<=len(v)-1)
                out.bank[i,j,path,keep]=sp(u[keep])
    assert np.isfinite(out.bank).all()
    return out


def build(p,h,params):
    ph,s,lag,drift=params
    f,rot=h[2:4]
    carrier=read(p.seed).frequency
    bank=[warped(p.z,BAND,carrier,lag,ph+j-1,drift) for j in TIMINGS]
    np.testing.assert_allclose(warped(p.z,BAND,carrier,lag,ph,0.).bank,
                               shifted(p.z,BAND,carrier,lag,ph).bank,atol=1e-8)
    def earlier(z,b,c,d,phase):
        return warped(z,b,c,d,phase+ph-s,drift)
    def scale_shift(z,b,c,d,phase):
        return warped(z,b,c,d,phase,drift)
    with patch('kernel547.shifted',earlier):
        prior=previous(p,bank[0],f)
    with patch('predictive550.shifted',scale_shift):
        scale=history_scale(p,ph-s,lag,f,prior)
    return bank,f,rot,prior,scale


def run():
    seen=set()
    for n,p,h,y in cases():
        if n==5472003 or p.seed in seen:
            continue
        seen.add(p.seed)
        start=process_time()
        v=estimate_drift(p,h)
        build(p,h,v)
        print('CPU',round(process_time()-start,3),flush=True)


if __name__=='__main__':
    run()
