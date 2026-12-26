# SPDX-License-Identifier: GPL-3.0-or-later
"""Separate adaptation of the rival to the clean target from template error.
Only synthetic counterfactuals. All columns retain the same noisy history,
observations, masks and symmetric precision for each selected pair.
"""
from dataclasses import replace
from time import process_time
import numpy as np
from scipy.linalg import cho_factor, cho_solve
from margin549 import archive, replay
from predictive550 import fixtures, models, TIMINGS, PROBES, reference
from symmetric550 import residuals
from attribution550 import operator


def audit(n, p, group, bank, grid, f, prior, scale):
    rival, j, side, drops = PROBES[n]
    drop = drops[0]
    pair = [group[0], group[rival]]
    assert pair[0] == reference(p.seed, p.block)
    z = bank[TIMINGS.index(j)]
    rot = archive(p)[3]
    exact = replay(replace(p, before=pair[0], after=pair[1]))[3][1:, j]*rot
    y = grid[j]
    cov, residual = [], []
    for wave, signal in zip(models(z, pair)[1], exact):
        S, err = residuals(z, wave, side, f, prior, drop, y, exact[0], signal)
        held, fit, K, offset, _ = operator(z, wave, side, f, prior, drop)
        own = y[held]-offset-K@signal[fit]
        cov.append(S)
        residual.append(np.column_stack([err[:, 2], own, err[:, 1], err[:, 0]]))
    ch = cho_factor(np.mean(cov, axis=0), lower=True)
    noise = y[held]-exact[0, held]
    def energy(x):
        return (x.conj()*cho_solve(ch, x)).real.sum(0)/scale
    costs = np.stack([energy(x) for x in residual])
    np.testing.assert_allclose(costs[0, 1], costs[0, 2], atol=1e-9)
    gaps = costs[1]-costs[0]
    clean = np.stack([energy(x-noise[:, None]) for x in residual])
    model = clean[1]-clean[0]
    print(n, 'exact, own signal, common clean target, observed training',
          'margins', gaps.round(5).tolist(), 'without scoring noise', model.round(5).tolist(),
          'energy changes by alternative', np.diff(costs, axis=1).round(5).tolist(),
          'noise contribution', (gaps-model).round(5).tolist(), flush=True)


if __name__ == '__main__':
    for case in fixtures():
        if case[0] in PROBES:
            start = process_time()
            audit(*case)
            print('CPU', round(process_time()-start, 3), flush=True)
