# SPDX-License-Identifier: GPL-3.0-or-later
"""Fit path spacing on known preamble chips. No payload or channel labels."""
from unittest.mock import patch
from scipy.interpolate import CubicSpline
import passband533 as p
from passband533 import np, pulse, read, BANDS, TIMING

CASES = (5341205,5330305,5334201,5330304,5310204,5320602,5320606,4806902,5270602)


def estimate(r):
    samples = np.arange(104,len(r.signal)-104)
    y = r.signal[samples]
    scale = 1000/np.linalg.norm(y)**2
    slices = np.split(np.arange(len(y)),4)
    folds = [((np.arange(len(y)) < test[0]-32) | (np.arange(len(y)) > test[-1]+32),test)
             for test in slices] + [(np.ones(len(y),bool),np.array([],int))]
    # First reproduce the unrestricted integer fit. Refine only the winning
    # dual filter and a one-sample neighborhood, independently in each fold.
    fit = [[] for _ in folds]
    for band in BANDS:
        direct,echoes = p.templates(r,band,samples)
        for i,(train,test) in enumerate(folds):
            fit[i].append(p.fit_fold(y,direct,echoes,train,test))
    out = []
    for rows,(train,test) in zip(fit,folds):
        single = max(a[0] for a in rows)
        b = max(range(len(rows)),key=lambda j:rows[j][1][0])
        orig = rows[b][1]
        d = orig[2]
        lags = np.arange(4*d-4,4*d+5)
        lags = lags[(abs(lags)>=32)&(abs(lags)<=124)]
        response,peak = pulse(BANDS[b],r.frequency)
        tx = np.zeros(4*len(r.chips),complex)
        tx[::4] = r.chips
        v = np.convolve(tx,response)
        f = CubicSpline(np.arange(len(v))-peak,v)
        grid = samples[None,:]-TIMING[:,None]
        echoes = f(grid[None,:,:]-lags[:,None,None]/4)
        with patch.object(p,'LAGS',lags):
            _,best = p.fit_fold(y,f(grid),echoes,train,test)
        assert best[0] >= orig[0]-1e-9
        out.append((b,d,best[2]/4,(single[1]-best[1])*scale,(orig[1]-best[1])*scale))
    return out


if __name__ == '__main__':
    for seed in CASES:
        r = read(seed)
        a = np.array(estimate(r))
        print(seed, r.delay, 'filters', a[:,0], 'int', a[:,1], 'quarter', a[:,2],
              'over single', a[:4,3].round(3), 'over int', a[:4,4].round(3),flush=True)
