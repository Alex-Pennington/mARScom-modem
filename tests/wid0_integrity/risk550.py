# SPDX-License-Identifier: GPL-3.0-or-later
"""Conditional sign risk with independent scoring noise at fixed locks.
Use four disjoint training innovations per pair. Check each linear projection
with an independent filtered realization. These are word diagnostics only.
"""
from dataclasses import replace
from time import process_time
import numpy as np
from scipy.linalg import cho_factor, cho_solve
from scipy.special import ndtr
from covariance546 import response, real, adjoint
from margin549 import archive, replay, impulse, generate, sample
from predictive550 import fixtures, models, TIMINGS, PROBES, prior_normal
from attribution550 import operator, covariance

FIRST = {5481006: 5501001, 5481007: 5501011, 5471002: 5501021}


def examine(n, p, group, bank, grid, f, prior, scale):
    rival, j, side, drops = PROBES[n]
    z = bank[TIMINGS.index(j)]
    pair = [group[0], group[rival]]
    rot = archive(p)[3]
    _, white, sd, g, carrier, coords = replay(replace(p, before=pair[0], after=pair[1]))
    if n == 5471002:
        sd *= 10**.1
    clean = g[0,j]*rot
    first = FIRST[n]
    unit, filtered = generate(range(first, first+8))
    noises = sd*np.stack([sample(u, carrier, coords[j])*rot for u in filtered])
    # columns 0..3 get new training noise, 4 uses the archived innovation,
    # 5 clean target training and 6 exact synthetic alternatives.
    signals = np.vstack([clean+noises[:4], grid[j], clean])
    kernel, undo, t = response(impulse(), coords[j,0], carrier, len(clean))
    np.testing.assert_allclose(t, coords[j], rtol=0, atol=1e-9)
    pred, cov = [], []
    for wave, exact in zip(models(z, pair)[1], g[1:,j]):
        held, fit, K, offset, X = operator(z, wave, side, f, prior, drops[0])
        pred.append(np.vstack([signals[:,fit]@K.T+offset, (exact*rot)[held]]))
        D = np.column_stack([np.eye(len(held)), -K])
        R = covariance(f, np.r_[held,fit])
        A = X[held]-K@X[fit]
        cov.append(D@R@D.conj().T + A@np.linalg.solve(prior_normal(prior)[:-1,:-1], A.conj().T))
    left, right = pred
    out = []
    for S in (R[:len(held),:len(held)], np.mean(cov, axis=0)):
        ch = cho_factor(S, lower=True)
        v = cho_solve(ch, (left-right).T).T
        midpoint = (left+right)/2
        mean = ((clean[held]-midpoint)*v.conj()).real.sum(1)
        raw = real(v, (undo/rot)[held])
        slopes = np.stack([adjoint(u, held, t, kernel, len(white)) for u in raw])
        sigma = sd*np.linalg.norm(slopes,axis=1)
        for i in range(4):
            observed = clean[held]+noises[4+i,held]
            residual = np.stack([observed-left[i], observed-right[i]])
            costs = (residual.conj()*cho_solve(ch,residual.T).T).sum(1).real
            projected = mean[i]+sd*(unit[4+i,:len(white)]@slopes[i])
            np.testing.assert_allclose((costs[1]-costs[0])/2, projected,
                                       atol=1e-7, rtol=1e-8)
        historical = 2*((grid[j,held]-midpoint)*v.conj()).real.sum(1)/scale
        out.append(np.column_stack([mean/sigma, ndtr(-mean/sigma), historical]))
    a, b = out
    print(n,'archived margins, fit/clean/exact',a[4:,2].round(4),b[4:,2].round(4),
          'SD fixed/pooled', np.column_stack([a[:,0],b[:,0]]).round(4).tolist(),
          'fresh mean conditional error',np.round([a[:4,1].mean(),b[:4,1].mean()],7),
          'improved',int((b[:4,0]>a[:4,0]).sum()),flush=True)


if __name__ == '__main__':
    for case in fixtures():
        if case[0] in FIRST:
            start = process_time()
            examine(*case)
            print('CPU',round(process_time()-start,3),flush=True)
