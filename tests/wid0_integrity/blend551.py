# SPDX-License-Identifier: GPL-3.0-or-later
"""Bound the best margin possible by mixing gain trajectories.
Independent optimization per word and omission is an optimistic diagnostic.
Never select a receiver model by these bounds.
"""
from itertools import combinations
import numpy as np
from kernel547 import features, times
from predictive550 import prior_normal
from midpoint551 import probes, shared, gain, predict_pair, whiten, margin


def bound(a,b):
    # Rows are whitened residuals. Max squared norm occurs at a vertex.
    # For the minimum project zero onto every face's affine span, keeping
    # feasible projections. Verify global optimality by the supporting plane.
    x = np.column_stack((a.real,a.imag))
    best = np.inf
    for k in range(1,len(x)+1):
        for idx in combinations(range(len(x)),k):
            v = x[list(idx)]
            coef = np.linalg.lstsq((v[1:]-v[0]).T,-v[0],rcond=None)[0]
            w = np.r_[1-coef.sum(),coef]
            if w.min() < -1e-10:
                continue
            r = w@v
            if r@r < best:
                best,near = r@r,r
    assert ((x-near)@near).min() >= -1e-7
    return (abs(b)**2).sum(1).max()-best


def history(z,prior):
    C = prior_normal(prior)
    beta = np.linalg.solve(C[:-1,:-1],C[:-1,-1])
    return features(times(z))@beta.reshape(2,-1).T


def run():
    for n,drop,z,y,waves,f,prior,side,scale,exact,_ in probes():
        held,g,L = shared(z,y,waves,f,prior,side,scale,drop)
        def white(x):
            return whiten(L,x[...,held])
        obs = white(y)
        mid = gain(z,y,f,prior,side,drop,waves.mean(0))
        neutral = gain(z,y,f,prior,side,drop,z.bank.mean(1).sum(0).T)
        pool = [*g,mid,neutral,history(z,prior)]
        r = np.stack([obs-white(predict_pair(waves,u)) for u in pool])
        costs = (abs(r)**2).sum(2)
        limits = [bound(*r[:k].transpose(1,0,2)) for k in (2,3,4,5)]
        assert np.min(np.diff(limits))>=-1e-7
        assert limits[0]>=costs[0,1]-costs[1,0]-1e-7
        # Remove each contribution of candidate-specific gain independently.
        avg = white(predict_pair(waves,g.mean(0)))
        fit = white(predict_pair(waves,g))
        c,d = ((fit-avg).sum(0)/2, (fit-avg)[0]/2-(fit-avg)[1]/2)
        split = np.array([[margin(obs,avg+u*c+v*np.stack([d,-d]))
                           for v in (-1,0,1)] for u in (-1,0,1)])
        np.testing.assert_allclose(split[[0,2],[0,2]],
            [costs[0,1]-costs[1,0],costs[1,1]-costs[0,0]],atol=1e-7)
        print(n,drop,'common A B midpoint neutral history',
              (costs[:,1]-costs[:,0]).round(4),'bounds',np.round(limits,4),
              'center x diff',split.round(4).tolist(),flush=True)


if __name__=='__main__':
    run()
