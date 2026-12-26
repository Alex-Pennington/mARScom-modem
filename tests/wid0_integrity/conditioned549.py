# SPDX-License-Identifier: GPL-3.0-or-later
"""Retain guarded training, change the common waveform used to infer gain.
Pairwise alternatives and predictions are symmetric under word exchange.
Evaluate both directions at all timings without reference-based selection.
"""
from copy import copy
from stability549 import (np, gains, models, cases, Metric, FLIP, nominate,
                          process_time, reference, cho_solve_banded)
from direct549 import direct


def fit(z,y,f,prior,side,x):
    # gains() only uses the sum of digit means, and checks against predict.
    proxy = copy(z)
    proxy.bank = np.zeros_like(z.bank)
    proxy.bank[0] = x.T
    return gains(proxy,y,f,prior,side)


def precision(m):
    return cho_solve_banded((m.ch,True),np.eye(len(m.idx)))


def delete(m,pr,residuals):
    # Each row holds two candidate residuals on the same retained samples.
    r = residuals[...,m.idx]
    weighted = (r.reshape(-1,len(m.idx))@pr.T).reshape(r.shape)
    energy = (r.conj()*weighted).real.sum(-1)
    gap = energy[:,1]-energy[:,0]
    out = []
    for i in range(40):
        rows = np.flatnonzero(m.group==i)
        costs = energy[[-1,i]].copy()
        if len(rows):
            u = weighted[[-1,i]][:,:,rows].reshape(4,-1)
            v = np.linalg.solve(pr[np.ix_(rows,rows)],u.T)
            costs -= (u.conj()*v.T).real.sum(1).reshape(2,2)
        out.append(costs[:,1]-costs[:,0])
    return gap[-1],np.array(out)


def compare(z,y,f,rot,prior,side,x,check=False):
    m = Metric(z,side,f,rot)
    pr = precision(m)
    midpoint = x.mean(0)
    center = fit(z,y,f,prior,side,midpoint)
    if check:
        for k in (30,40):
            independent = direct(z,y,f,prior,side,None if k==40 else k,midpoint)
            np.testing.assert_allclose(center[k],independent,atol=1e-9,rtol=1e-8)
    own = np.stack([fit(z,y,f,prior,side,a) for a in x],axis=1)
    out = []
    for g in (center[:,None],own,own.mean(1,keepdims=True)):
        r = y-(x[None]*g).sum(-1)
        nominal,omit = delete(m,pr,r)
        out.append([nominal,omit[:,0].min(),omit[:,1].min(),
                    (omit[:,0]<=1e-7).sum(),(omit[:,1]<=1e-7).sum()])
    return np.array(out)


def run():
    for n,p,h,grid in cases():
        start = process_time()
        bank,_,f,rot,prior = h
        pick,words,_,pools = nominate(p,h,grid)
        pair = [pick,pick^(1<<FLIP)]
        support = [any(pick in pool for pool in pools[i::2]) for i in (0,1)]
        results = []
        for (z,_,_),j in zip(bank,(1,0,2)):
            x = models(z,pair)[1]
            for side in (0,1):
                row = compare(z,grid[j]*rot,f,rot,prior,side,x,n==5481007 and j==1)
                results.append(row)
                if n==5481007:
                    print(j,side,row.round(3).tolist(),flush=True)
        a = np.stack(results)
        print(n,'support',support,'error',None if n==5472003 else
              (pick^reference(p.seed,p.block)).bit_count(),
              'minima',a[:,:,:3].min(0).round(3).tolist(),
              'failures',np.column_stack([(a[:,:,0]<=1e-7).sum(0),
                                          a[:,:,3:].sum(0)]).astype(int).tolist(),
              'CPU',round(process_time()-start,3),flush=True)


if __name__=='__main__':
    run()
