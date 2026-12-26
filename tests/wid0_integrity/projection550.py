# SPDX-License-Identifier: GPL-3.0-or-later
"""Retrospective representation check on exact synthetic alternatives.
Fit each waveform to itself. Full evaluation-set projections are oracle
bounds on waveform error only. They cannot be used for admission.
"""
from dataclasses import replace
from time import process_time
import numpy as np
from scipy.linalg import cholesky, solve_triangular
from predictive550 import fixtures, models, TIMINGS, PROBES, design, times, prior_normal
from margin549 import archive, replay
from attribution550 import operator
from symmetric550 import residuals


def audit(n, p, group, bank, grid, f, prior, scale):
    rival, j, side, drops = PROBES[n]
    drop = drops[0]
    pair = [group[0], group[rival]]
    z = bank[TIMINGS.index(j)]
    rot = archive(p)[3]
    exact = replay(replace(p, before=pair[0], after=pair[1]))[3][1:, j]*rot
    y = grid[j]
    waves = models(z, pair)[1]
    cov = [residuals(z, w, side, f, prior, drop, y, exact[0], x)[0]
           for w, x in zip(waves, exact)]
    L = cholesky(np.mean(cov, axis=0), lower=True)
    def whiten(x):
        return solve_triangular(L, x, lower=True)
    predictions = []
    for w, x in zip(waves, exact):
        held, fit, K, offset, X = operator(z, w, side, f, prior, drop)
        target = whiten(x[held])
        A = whiten(design(w, times(z))[held])
        np.testing.assert_allclose(A, whiten(X[held]), atol=1e-9)
        # Hold the gain basis and regularizer fixed. Add earlier history
        # separately from restricting observations to real training masks.
        def project(normal):
            rhs = A.conj().T@target + normal[:-1, -1]
            return A@np.linalg.solve(A.conj().T@A+normal[:-1, :-1], rhs)
        ridge = np.eye(A.shape[1]+1)*prior[1]
        free, _, rank, _ = np.linalg.lstsq(A, target, rcond=1e-10)
        estimates = [target, A@free, project(ridge), project(prior_normal(prior)),
                     whiten(offset+K@x[fit])]
        predictions.append(np.stack(estimates))
        print(n,'rank',rank,'normalized squared waveform errors',
              ((abs(predictions[-1]-target)**2).sum(1)/scale).round(4), flush=True)
    a,b = predictions
    for label,obs in [('clean',exact[0]),('observed',y)]:
        u = whiten(obs[held])
        margin = (abs(u-b)**2-abs(u-a)**2).sum(1)/scale
        print(n,label,'exact/free/ridge/history/guarded',margin.round(5),flush=True)


if __name__ == '__main__':
    for case in fixtures():
        if case[0] in PROBES:
            start = process_time()
            audit(*case)
            print('CPU',round(process_time()-start, 3),flush=True)
