# SPDX-License-Identifier: GPL-3.0-or-later
"""Cross both residuals with the same precision. Also test the precision
of the pooled covariance and compare to exact synthetic waveform pairs.
The latter and the clean training arm are retrospective diagnostics.
"""
from dataclasses import replace
import numpy as np
from scipy.linalg import cho_factor, cho_solve
from attribution550 import operator, covariance
from margin549 import archive, replay
from predictive550 import (fixtures, models, prior_normal, TIMINGS,
                           PROBES, process_time, reference)


def residuals(z, wave, side, f, prior, drop, y, clean, exact):
    held, fit, K, offset, X = operator(z, wave, side, f, prior, drop)
    R = covariance(f, np.r_[held, fit])
    D = np.column_stack([np.eye(len(held)), -K])
    A = X[held]-K@X[fit]
    S = D@R@D.conj().T + A@np.linalg.solve(prior_normal(prior)[:-1, :-1], A.conj().T)
    err = np.column_stack([y[held]-offset-K@y[fit],
                           y[held]-offset-K@clean[fit],
                           y[held]-exact[held]])
    return S, err


def compare(left, right, scale):
    a, b = left[0], right[0]
    err = np.column_stack([left[1], right[1]])
    prices, det = [], []
    for S in (a, b, (a+b)/2):
        ch = cho_factor(S, lower=True)
        q = (err.conj()*cho_solve(ch, err)).sum(0).real/scale
        prices.append(q.reshape(2, 3))
        det.append(2*np.log(ch[0].diagonal().real).sum())
    prices = np.array(prices)
    individual = prices[1, 1]-prices[0, 0]+det[1]-det[0]
    shared = prices[:, 1]-prices[:, 0]
    return np.vstack([individual, shared, shared[:2].mean(0)])


def run():
    expected = {5481006: 5.91605, 5481007: 7.16589, 5471002: -10.89463}
    for n, p, group, bank, grid, f, prior, scale in fixtures():
        if n not in PROBES:
            continue
        start = process_time()
        rival, j, side, drops = PROBES[n]
        z = bank[TIMINGS.index(j)]
        pair = [group[0], group[rival]]
        assert pair[0] == reference(p.seed, p.block)
        waves = models(z, pair)[1]
        exact = replay(replace(p, before=pair[0], after=pair[1]))[3][:, j]*archive(p)[3]
        np.testing.assert_allclose(exact[0], exact[1], atol=1e-8)
        for drop in [*drops, 40]:
            data = [residuals(z, w, side, f, prior, drop, grid[j], exact[0], x)
                    for w, x in zip(waves, exact[1:])]
            table = compare(*data, scale)
            if drop == drops[0]:
                np.testing.assert_allclose(table[0, 0], expected[n], rtol=0, atol=1e-5)
            print(n, drop, 'individual, left, right, pooled cov, mean precision',
                  'observed/clean training/exact', table.round(4).tolist(), flush=True)
        print('CPU', round(process_time()-start, 3), flush=True)


if __name__ == '__main__':
    run()
