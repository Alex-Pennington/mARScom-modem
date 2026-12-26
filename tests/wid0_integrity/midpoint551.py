# SPDX-License-Identifier: GPL-3.0-or-later
"""Factor conditional WID 0 margins into the midpoint and difference.
Hold forecast550 geometry, masks and pooled covariance fixed. Clean
waveforms are retrospective synthetic diagnostics only.
"""
from dataclasses import replace
from time import process_time
import numpy as np
from scipy.linalg import cholesky, solve_triangular
from forecast550 import cases, shortlist, forecast, anchors, reference
from predictive550 import TIMINGS, PROBES, history_scale, models, masks
from direct549 import direct
from symmetric550 import residuals
from margin549 import replay


def probes():
    ordered = {n: (p,h,y) for n,p,h,y in cases() if n in PROBES or n==5472003}
    cache = {}
    for n in (5471002,5481006,5481007,5472003):
        p,h,grid = ordered[n]
        group,support,full = shortlist(p,h,grid)
        if not support or full.min()<=1e-7:
            print(n, 'abstain', support, full.round(3), flush=True)
            assert n==5472003
            continue
        if p.seed not in cache:
            bank,f,rot,prior = forecast(p,h)
            recent,lag = anchors(p,h[0][0][0].lag)[1]
            cache[p.seed] = bank,f,rot,prior,history_scale(p,recent,lag,f,prior)
        bank,f,rot,prior,scale = cache[p.seed]
        rival,j,side,drops = PROBES[n]
        pair = [group[0],group[rival]]
        assert pair[0]==reference(p.seed,p.block)
        assert (pair[0]^pair[1]).bit_count()=={5471002:12,5481006:5,5481007:1}[n]
        z = bank[TIMINGS.index(j)]
        waves = models(z,pair)[1]
        trial = replace(p,before=pair[0],after=pair[1])
        _,_,sd,g,carrier,t = replay(trial)
        np.testing.assert_allclose(g[1],g[0],rtol=0,atol=1e-8)
        if n==5471002:
            sd *= 10**.1
        for drop in ([40,*drops] if n==5471002 else drops):
            yield (n,drop,z,grid[j]*rot,waves,f,prior,side,scale,g[1:,j]*rot,
                   (rot,sd,carrier,t[j]))


def gain(z,y,f,prior,side,drop,wave):
    return direct(z,y,f,prior,side,None if drop==40 else drop,wave)


def predict_pair(waves, gains):
    return (waves*gains).sum(-1)


def shared(z,y,waves,f,prior,side,scale,drop):
    # This weighting depends on the two designs and the history only.
    digit,test,_,_ = masks(z,side)
    held = np.flatnonzero(test & (digit!=drop))
    gains = np.stack([gain(z,y,f,prior,side,drop,w) for w in waves])
    covs = []
    for w,g in zip(waves,gains):
        S,err = residuals(z,w,side,f,prior,drop,y,y,y)
        np.testing.assert_allclose(err[:,0],(y-(g*w).sum(1))[held],atol=1e-8)
        covs.append(S)
    L = cholesky(scale*(covs[0]+covs[1])/2,lower=True)
    return held,gains,L


def whiten(L, rows):
    return solve_triangular(L,rows.T,lower=True).T


def margin(y,pair):
    a,b = pair
    return 2*np.vdot(a-b,y-(a+b)/2).real


def dissect(y,pair,exact):
    a,b = pair
    c,d = exact
    vals = np.array([margin(y,pair),2*np.vdot(a-b,y-(c+d)/2).real,
                     2*np.vdot(c-d,y-(a+b)/2).real,margin(y,exact)])
    direct_gap = (abs(y-b)**2-abs(y-a)**2).sum()
    np.testing.assert_allclose(vals[0],direct_gap,atol=1e-8)
    np.testing.assert_allclose(vals[0]-vals[1]-vals[2]+vals[3],
                               -np.vdot((a-b)-(c-d),(a+b)-(c+d)).real,atol=1e-8)
    return vals


def run():
    for n,drop,z,y,waves,f,prior,side,scale,exact,_ in probes():
        start = process_time()
        held,gains,L = shared(z,y,waves,f,prior,side,scale,drop)
        def white(x):
            return whiten(L,x[...,held])
        obs = white(y)
        oracle = white(exact)
        fitted = white(predict_pair(waves,gains))
        print(n,drop,'fitted/true center/true difference/exact',
              dissect(obs,fitted,oracle).round(5),
              'clean score',dissect(oracle[0],fitted,oracle).round(5),flush=True)
        options = [gains[::-1],gains[0],gains[1],gains.mean(0),
                   gain(z,y,f,prior,side,drop,waves.mean(0))]
        print('swap, both A, both B, mean, midpoint fit',
              np.round([margin(obs,white(predict_pair(waves,g))) for g in options],5),
              'CPU',round(process_time()-start,3),flush=True)


if __name__=='__main__':
    run()
