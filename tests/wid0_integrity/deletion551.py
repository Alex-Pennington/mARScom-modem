# SPDX-License-Identifier: GPL-3.0-or-later
"""Falsify single global history blends via whole-digit score deletion.
Hold the training map and weighting model fixed, restricting the covariance
before inversion. Check decisive constraints via direct solves.
"""
import numpy as np
from scipy.linalg import cho_solve, cholesky
from history551 import (cases, shortlist, forecast, anchors, history_scale, shared,
                        predict_pair, history, models, TIMINGS, reference,
                        polynomial, intervals, whiten, process_time)
from predictive550 import masks


def remove(z,side,held,L,obs,a,b):
    # Residual r and slope u yield ||r + t*u||_P squared.
    P = cho_solve((L,True),np.eye(len(L)))
    x = np.vstack([obs-a,a-b])
    v = P@x.T
    G = x.conj()@v
    digits = masks(z,side)[0][held]
    rows = []
    for d in range(40):
        k = np.flatnonzero(digits==d)
        H = G-v[k].conj().T@np.linalg.solve(P[np.ix_(k,k)],v[k]) if len(k) else G
        rows.append([H[1,1]-H[0,0],2*(H[1,3]-H[0,2]),H[3,3]-H[2,2]])
    return np.array(rows).real,digits


def run():
    data = {n:(p,h,y) for n,p,h,y in cases()}
    start = process_time()
    # Necessary lower bound from the independently computed nested refit.
    constraints = []
    for n,r,j,s,d in [(5471002,2,0,1,12)]+[
            (n,r,j,s,40) for n,r,s in
            [(5471002,3,1),(5481006,3,0),(5481007,1,0),(5481005,2,0),
             (5471002,2,1),(5481006,3,1)] for j in (1,0,2)]:
        p,h,y = data[n]
        group,support,full = shortlist(p,h,y)
        assert support and full.min()>1e-7 and group[0]==reference(p.seed,p.block)
        bank,f,rot,prior = forecast(p,h)
        recent,lag = anchors(p,h[0][0][0].lag)[1]
        scale = history_scale(p,recent,lag,f,prior)
        z = bank[TIMINGS.index(j)]
        waves = models(z,[group[0],group[r]])[1]
        obs = y[j]*rot
        held,g,L = shared(z,obs,waves,f,prior,s,scale,d)
        a,b = [predict_pair(waves,u)[:,held] for u in (g,history(z,prior))]
        obs = obs[held]
        nominal = polynomial(whiten(L,obs),whiten(L,a),whiten(L,b))
        constraints.append(nominal)
        if d!=40:
            print('nested',n,r,j,s,d,nominal,intervals(constraints),flush=True)
            continue
        rows,digits = remove(z,s,held,L,obs,a,b)
        weakest = int(rows.sum(1).argmin())
        checks = {weakest,int(rows[:,0].argmin())}
        before = intervals(constraints)
        for k,row in enumerate(rows):
            constraints.append(row)
            if before and np.polynomial.polynomial.polyval(before[0][0],row)<=1e-7:
                checks.add(k)
        for k in sorted(checks):
            keep = digits!=k
            small = cholesky(L[keep]@L[keep].conj().T,lower=True)
            c = polynomial(*[whiten(small,u[...,keep]) for u in (obs,a,b)])
            np.testing.assert_allclose(rows[k],c,atol=1e-7)
            print('direct',k,c.round(6),intervals([c]),flush=True)
        possible = intervals(constraints)
        print(n,r,(group[0]^group[r]).bit_count(),j,s,'history intact/min/count',
              round(nominal.sum(),5),round(rows[weakest].sum(),5),
              int((rows.sum(1)<=1e-7).sum()),'worst',weakest,'possible',possible,
              'CPU',round(process_time()-start,3),flush=True)
        if not possible:
            return


if __name__=='__main__':
    run()
