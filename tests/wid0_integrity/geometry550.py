# SPDX-License-Identifier: GPL-3.0-or-later
"""Profile sample phase and lag against an exact clean control word.
Keep weighting frozen. Carry the geometry to the rival without refitting
geometry. Oracle diagnosis only, with no decision or tuning on fresh data.
"""
from dataclasses import replace
from time import process_time
import numpy as np
from scipy.linalg import cholesky, solve_triangular
from scipy.optimize import minimize
from scipy.interpolate import CubicSpline
from phase537 import pulse, chips, read, shifted
from alignment549 import BAND, anchors
from margin549 import archive, replay, encode
from predictive550 import fixtures, models, TIMINGS, PROBES, design, times, masks
from symmetric550 import residuals


def run():
    n, p, group, bank, grid, f, prior, scale = next(c for c in fixtures() if c[0]==5471002)
    start = process_time()
    rival, j, side, drops = PROBES[n]
    drop = drops[0]
    pair = [group[0], group[rival]]
    z = bank[TIMINGS.index(j)]
    h = archive(p)
    estimates = anchors(p, h[0][0][0].lag)
    phase, lag = estimates[-1]
    exact = replay(replace(p, before=pair[0], after=pair[1]))[3][1:, j]*h[3]
    digit, test, _, _ = masks(z, side)
    held = np.flatnonzero(test & (digit != drop))
    waves = models(z, pair)[1]
    cov = [residuals(z, w, side, f, prior, drop, grid[j], exact[0], x)[0]
           for w, x in zip(waves, exact)]
    L = cholesky(np.mean(cov, axis=0), lower=True)
    def whiten(x):
        return solve_triangular(L, x, lower=True)
    target = whiten(exact[:,held].T).T
    obs = whiten(grid[j,held])
    carrier = read(p.seed).frequency
    # Match rank535's finite support and per-digit spline boundaries.
    impulse, peak = pulse(BAND, carrier)
    pulses = []
    for symbols in chips()[np.arange(40), encode(pair)[0]]:
        tx = np.zeros(125, complex)
        tx[::4] = symbols
        response = np.convolve(tx, impulse)
        pulses.append(CubicSpline(np.arange(len(response)), response, extrapolate=False))
    coord = 2*(held+z.start)+j-1+peak
    def wave(ph,d):
        grid_points = coord[:,None]+ph-np.array([0,d])
        out = np.zeros_like(grid_points, complex)
        for i, spline in enumerate(pulses):
            u = grid_points-128*i
            keep = (u >= 0) & (u <= spline.x[-1])
            out[keep] += spline(u[keep])
        return out
    np.testing.assert_allclose(wave(phase,lag),waves[0,held],atol=1e-8)
    basis = np.polynomial.legendre.legvander(times(z)[held],2)
    def profile(ph,d):
        X = (wave(ph,d)[:,:,None]*basis[:,None,:]).reshape(len(held),6)
        A = whiten(X)
        r = target[0]-A@np.linalg.lstsq(A,target[0],rcond=None)[0]
        return np.vdot(r,r).real/scale
    print('anchors', estimates.round(5).tolist(),flush=True)
    for label, use in [('pooled', []), ('recent', []), ('phase',[0]), ('lag',[1]), ('both',[0,1])]:
        params = estimates[-2 if label=='recent' else -1].copy()
        if use:
            def cost(x):
                point = params.copy()
                point[use] = x
                return profile(*point)
            result = minimize(cost,params[use],method='L-BFGS-B',
                              bounds=[(params[i]-2,params[i]+2) for i in use])
            assert result.success and max(abs(result.x-params[use]))<1.999
            params[use] = result.x
        ph,d = params
        model = shifted(p.z,BAND,carrier,d,ph+j-1)
        projected = []
        for w, truth in zip(models(model,pair)[1],target):
            A = whiten(design(w,times(z))[held])
            projected.append(A@np.linalg.lstsq(A,truth,rcond=1e-10)[0])
        errors = (abs(target-projected)**2).sum(1)/scale
        costs = (abs(obs-projected)**2).sum(1)/scale
        print(label, params.round(5), 'quadratic',round(profile(ph,d),4),
              'free errors',errors.round(4),'gap',round(costs[1]-costs[0],5),flush=True)
    print('CPU',round(process_time()-start,3))


if __name__ == '__main__':
    run()
