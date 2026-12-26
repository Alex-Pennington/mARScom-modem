# SPDX-License-Identifier: GPL-3.0-or-later
"""Propagate shared training and observation errors across digit boundaries.
Compare original linear fits to joint conditional predictions. Each digit
retains its training guard. The stacked score is a diagnostic surrogate.
"""
import numpy as np
from scipy.linalg import cho_factor, cho_solve, block_diag
from direct549 import independent, direct
from margin549 import impulse, LOAD
from predictive550 import (fixtures, models, prior_normal, masks, design, times,
                           white, PROBES, TIMINGS, process_time)


def covariance(freq, rows):
    h = impulse()[9600-33:9600+513]
    lag = np.correlate(h, h, 'full')[len(h)-1::2]
    lag = lag/lag[0].real*np.exp(-2j*np.pi*freq*np.arange(len(lag))/4800)
    delta = rows[:, None]-rows
    c = np.r_[lag, 0][np.minimum(abs(delta), len(lag))]
    c[delta < 0] = c[delta < 0].conj()
    c[np.diag_indices_from(c)] += LOAD
    return c


def evaluate(z, y, f, prior, scale, side, wave, drop, check):
    digit, test, train, allowed = masks(z, side)
    scored = np.flatnonzero(test & (digit != drop))
    training = np.flatnonzero(train & allowed[drop])
    rows = np.r_[scored, training]
    cut = len(scored)
    noise = covariance(f, rows)
    data = design(wave, times(z))[rows]
    normal = prior_normal(prior)
    inv = np.linalg.inv(normal[:-1, :-1])
    residual = y[rows]-data@(inv@normal[:-1, -1])
    marginal = noise + data@inv@data.conj().T
    train_cov = marginal[cut:, cut:]
    cross = marginal[:cut, cut:]
    original = np.zeros_like(cross)
    joint = np.zeros_like(cross)
    for j in np.unique(digit[scored]):
        out = np.flatnonzero(digit[scored] == j)
        keep = np.flatnonzero(allowed[j, training])
        where = np.ix_(out, keep)
        X = data[cut+keep]
        filt = block_diag(*(white(int(count), f) for count in
                            np.unique(digit[training[keep]], return_counts=True)[1]))
        rhs = (filt@X).conj().T@filt
        original[where] = data[out]@np.linalg.solve(normal[:-1, :-1]+rhs@X, rhs)
        chol = cho_factor(train_cov[np.ix_(keep, keep)])
        joint[where] = cho_solve(chol, cross[where].conj().T).conj().T
    costs = []
    for K in (original, joint):
        err = residual[:cut]-K@residual[cut:]
        if check and K is original:
            g = direct(z, y, f, prior, side, None if drop==40 else drop, wave)
            np.testing.assert_allclose(err, (y-(g*wave).sum(1))[scored], atol=1e-8)
        # [I,-K] V [I,-K]* includes correlations between different refits.
        prod = K@cross.conj().T
        S = marginal[:cut, :cut]-prod-prod.conj().T+(K@train_cov)@K.conj().T
        if check:
            np.testing.assert_allclose(S, S.conj().T, atol=1e-9)
            idx = np.arange(0, cut, 17)
            D = np.column_stack([np.eye(cut)[idx], -K[idx]])
            np.testing.assert_allclose(S[np.ix_(idx, idx)], D@marginal@D.conj().T,
                                       atol=1e-9)
        ch = cho_factor(S, lower=True)
        q = np.vdot(err, cho_solve(ch, err)).real/scale
        logdet = 2*np.log(np.diag(ch[0]).real).sum()
        costs.extend([q, q+logdet])
        if K is original:
            fixed = np.vdot(err, cho_solve(cho_factor(noise[:cut, :cut]), err)).real
            old = err
    return np.array([fixed, *costs]), old, scored


def run():
    for n, p, group, bank, grid, f, prior, scale in fixtures():
        if n not in PROBES:
            continue
        rival, j, side, drops = PROBES[n]
        z = bank[TIMINGS.index(j)]
        waves = models(z, [group[0], group[rival]])[1]
        for drop in [*drops, 40]:
            start = process_time()
            a, b = [evaluate(z, grid[j], f, prior, scale, side, wave, drop, True)
                    for wave in waves]
            gap = b[0]-a[0]
            full = np.zeros((2, grid.shape[1]), complex)
            full[:, a[2]] = np.stack([a[1], b[1]])
            np.testing.assert_allclose(gap[0], independent(a[2], f, full),
                                       atol=1e-7, rtol=0)
            print(n, drop, 'fixed raw, propagated quad/full, conditional quad/full',
                  gap.round(5).tolist(), 'CPU', round(process_time()-start, 3), flush=True)


if __name__ == '__main__':
    run()
