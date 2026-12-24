# SPDX-License-Identifier: GPL-3.0-or-later
"""Fit timing intercept and sample-rate error from three agreed payload blocks.
Inputs are disjoint subsets of earlier received chips. Keep the native loop.
"""
from copy import copy
from scipy.interpolate import CubicSpline
from rank535 import pulse
import json
from scipy.optimize import minimize
import numpy as np
from phase537 import (CASES, WORK, source, trace, root, passes, grid, digits,
                      chips, response, read, BANDS, times, shifted)

LENGTH = 5120


def clock(seed):
    p = root/str(seed)/f'{seed}.pre'
    if not p.exists():
        p = WORK.parent/'delay531'/f'{seed}.pre'
    return float(np.fromfile(p,count=6)[4])


def measure(case,frozen=None):
    s,a,indices,j = case
    folder,prefix = source(j)
    if a<2 or any(len(set(passes(s,i,folder,prefix)))!=1 for i in range(a-2,a+1)):
        print(s,'insufficient agreed history',flush=True)
        return None
    if frozen is None:
        frozen = json.loads((WORK/'phase.json').read_text())[str(s)]
    tau = trace(s,j)
    r = read(s)
    d,band = frozen['delay'],BANDS[frozen['band']]
    rate = clock(s)
    samples = [[],[]]
    for i in range(a-2,a+1):
        z = grid(s,i,folder,prefix)
        w = passes(s,i,folder,prefix)[0]
        enc = digits((np.array([[w]])>>np.arange(40))&1)[0]
        f = response(chips()[np.arange(40),enc].ravel(),band,r.frequency)
        n = z.start+np.arange(z.y.shape[1])
        basis = np.polynomial.legendre.legvander(times(z),2)
        valid = (n%320>=z.guard)&(n%320<320-z.guard)&(n>=64)&(n<2496)
        for side in (0,1):
            use = valid&((n//320)%2==side)
            samples[side].append((i,f,2*n[use],basis[use],z.y[1,use]))
    def loss(params,side):
        origin,slope = params
        # Template coordinate = center sample time relative to transmitted
        # block. The native grid cancels rate within each block only.
        ratio = rate/(1+slope/LENGTH)
        total = 0.
        for i,f,k,basis,y in samples[side]:
            x = origin+(i-a)*slope+(k+tau[i])/ratio
            design = f(x[:,None]-np.array([0.,d]))
            mat = (design[:,:,None]*basis[:,None,:]).reshape(len(k),6)
            coef,_,rank,_ = np.linalg.lstsq(mat,y,rcond=None)
            assert rank==6
            total += np.linalg.norm(y-mat@coef)**2/np.linalg.norm(y)**2
        return total
    predictions = []
    for side in (0,1):
        start = frozen['origins'][2+side]
        options = [(loss([start,k],side),k) for k in np.arange(-1.5,1.51,.25)]
        fit = minimize(loss,[start,min(options)[1]],args=(side,),method='L-BFGS-B',
                       bounds=[(-3,3),(-1.5,1.5)],tol=1e-10)
        assert fit.success and np.all(abs(fit.x)<[3,1.5])
        origin,slope = fit.x
        ratio = rate/(1+slope/LENGTH)
        offsets = {str(i):origin+(i-a)*slope+tau[i]/ratio for i in indices}
        baseline = minimize(lambda x:loss([x[0],0],side),[start],bounds=[(-3,3)])
        assert baseline.success
        improvement = loss([baseline.x[0],0],1-side)-loss(fit.x,1-side)
        print(s,side,'receiver ppm',round((rate-1)*1e6,2),'predicted ppm',
              round((ratio-1)*1e6,2),'held improvement',round(improvement*1000,3),
              'shifts',np.round(list(offsets.values()),3),flush=True)
        predictions.append(dict(ratio=ratio,offsets=offsets,improvement=improvement))
    return predictions


def warped(z,band,freq,d,rate,offset):
    n = z.start+np.arange(z.y.shape[1])
    m = copy(z)
    m.bank = np.zeros_like(z.bank)
    m.lag = d
    impulse,peak = pulse(band,freq)
    for i,row in enumerate(chips()):
        for j,seq in enumerate(row):
            # Build the spline on exactly the same finite interval as translate.
            tx = np.zeros(125,complex)
            tx[::4] = seq
            v = np.convolve(tx,impulse)
            f = CubicSpline(np.arange(len(v)),v,extrapolate=False)
            for path in (0,1):
                x = 2*n/rate+offset-i*128+peak-path*d
                keep = (x>=f.x[0])&(x<=f.x[-1])
                m.bank[i,j,path,keep] = f(x[keep])
    assert np.isfinite(m.bank).all()
    return m


if __name__=='__main__':
    predictions = {case[0]:measure(case) for case in CASES}
    with (WORK/'drift.json').open('x') as f:
        json.dump(predictions,f,sort_keys=True)
