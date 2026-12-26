# SPDX-License-Identifier: GPL-3.0-or-later
"""Ablate covariance terms while holding the 549 predictions fixed.
Repeat the sign check on clean and mixed synthetic samples. Verify the
full result independently against the joint calculation.
"""
import numpy as np
from scipy.linalg import cho_factor, cho_solve
from margin549 import replay
from predictive550 import (fixtures, models, prior_normal, masks, design, times,
                           white, PROBES, TIMINGS, process_time)
from joint550 import covariance


def operator(z, wave, side, f, prior, drop):
    digit, test, train, allowed = masks(z, side)
    held = np.flatnonzero(test & (digit != drop))
    fit = np.flatnonzero(train & allowed[drop])
    X = design(wave, times(z))
    base = prior_normal(prior)
    K = np.zeros((len(held), len(fit)), complex)
    offset = np.empty(len(held), complex)
    for j in np.unique(digit[held]):
        out = np.flatnonzero(digit[held] == j)
        valid = allowed[j, fit]
        # Accumulate X* R^-1 for the surviving training intervals only.
        rhs = np.zeros((X.shape[1], len(fit)), complex)
        for i in np.unique(digit[fit[valid]]):
            use = np.flatnonzero(valid & (digit[fit] == i))
            assert np.all(np.diff(fit[use]) == 1)
            w = white(len(use), f)
            rhs[:, use] = (w@X[fit[use]]).conj().T@w
        A = base[:-1, :-1] + rhs@X[fit]
        map_to_held = np.linalg.solve(A.T, X[held[out]].T).T
        K[out] = map_to_held@rhs
        offset[out] = map_to_held@base[:-1, -1]
    return held, fit, K, offset, X


def score(S, err, scale):
    ch = cho_factor(S, lower=True)
    energy = (err.conj()*cho_solve(ch, err)).sum(0).real/scale
    logdet = 2*np.log(ch[0].diagonal().real).sum()
    return np.r_[energy+logdet, logdet]


def measure(z, wave, y, clean, side, f, prior, scale, drop):
    held, fit, K, offset, X = operator(z, wave, side, f, prior, drop)
    # Clean, scoring noise only, training noise only, both.
    r = clean[held]-offset-K@clean[fit]
    test_error = y[held]-clean[held]
    fit_error = K@(clean[fit]-y[fit])
    err = np.column_stack([r, r+test_error, r+fit_error, r+test_error+fit_error])
    R = covariance(f, np.r_[held, fit])
    n = len(held)
    H = R[:n, :n]
    B = X[held]-K@X[fit]
    gain = B@np.linalg.solve(prior_normal(prior)[:-1, :-1], B.conj().T)
    train = K@R[n:, n:]@K.conj().T
    cross = K@R[n:, :n]
    both = H+gain+train
    full = both-cross-cross.conj().T
    return np.stack([score(S, err, scale) for S in (H, H+gain, H+train, both, full)])


def run():
    targets = {5481006: 5.91605, 5481007: 7.16589, 5471002: -10.89463}
    for n, p, group, bank, grid, f, prior, scale in fixtures():
        if n not in targets:
            continue
        start = process_time()
        rival, j, side, drops = PROBES[n]
        z = bank[TIMINGS.index(j)]
        wave = models(z, [group[0], group[rival]])[1]
        clean = replay(p)[3][0, j]
        # Same rotation as archive. Recover it from the receiver history.
        from margin549 import archive
        rot = archive(p)[3]
        a,b = [measure(z, w, grid[j], clean*rot, side, f, prior, scale, drops[0])
               for w in wave]
        gap = b-a
        np.testing.assert_allclose(gap[-1, 3], targets[n], atol=1e-5, rtol=0)
        print(n, 'held, gain, training, both, full. clean/score/train/all/logdet',
              gap.round(4).tolist(), 'CPU', round(process_time()-start, 3), flush=True)


if __name__ == '__main__':
    run()
