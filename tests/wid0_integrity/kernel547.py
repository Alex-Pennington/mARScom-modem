# SPDX-License-Identifier: GPL-3.0-or-later
"""Test a Gaussian fading prior versus weighted linear gain training.
Condition on the archived preceding agreement, preamble and carrier.
No training on following blocks. Target-only and preceding-plus-target
share the same prior scale from the previous agreed payload word.
"""
from functools import lru_cache
import numpy as np
from projection547 import clips, residuals, summarize
from previous544 import shifted, passband533, times, passes, matrix
from transfer546 import stock, root
from clock537 import trace
from weight544 import whitening


def features(t, spread=.5):
    # Frequencies have SD spread/2. Center the two words at their boundary.
    # Truncate exp(x*y) in exp(-x^2/2) exp(-y^2/2) exp(x*y).
    x = (t+1)*(1280/4800)*np.pi*spread
    cols = [np.exp(-x*x/2)]
    for j in range(1, 12):
        cols.append(cols[-1]*x/np.sqrt(j))
    return np.column_stack(cols)


def design(x, t):
    return (x[:, :, None]*features(t)[:, None, :]).reshape(len(t), -1)


@lru_cache(None)
def white(n, f):
    return whitening(n, f, .001)


def sections(z, data, f):
    k = z.start+np.arange(len(data))
    out = []
    for j in range(40):
        rows = data[k//64 == j]
        out.append(white(len(rows), f) @ rows)
    return np.vstack(out)


def previous(p, z, freq):
    old = stock.grid(p.seed, p.block-1, root, 'stock')
    agreed = passes(p.seed, p.block-1, root, 'stock')
    assert len(set(agreed)) == 1
    tau = trace(p.seed, None)
    shift = tau[p.block-1]-tau[p.block]
    carrier = passband533.read(p.seed).frequency
    model = shifted(old, (450,2550), carrier, z.lag, shift)
    x = matrix(model, agreed[0])
    t = times(old)-2
    y = old.y[1]*np.exp(-2j*np.pi*(freq-carrier)*t*1280/4800)
    basis = np.polynomial.legendre.legvander(times(old), 2)
    a = (x[:, :, None]*basis[:, None, :]).reshape(len(t), -1)
    prior = sections(old, np.column_stack([a, y]), freq)
    fit, err, rank, _ = np.linalg.lstsq(prior[:, :-1], prior[:, -1], rcond=None)
    assert rank == 6
    power = np.mean(abs(basis @ fit.reshape(2, -1).T)**2)
    noise = err.item()/(len(prior)-6)
    history = sections(old, np.column_stack([design(x, t), y]), freq)
    assert power > 0 and noise > 0
    return history.conj().T @ history, noise/power


def gram(data, freq):
    rows = white(len(data), freq) @ data
    return rows.conj().T @ rows


def predict(z, y, freq, prior, carry=True, side=None):
    history, penalty = prior
    t = times(z)
    k = z.start+np.arange(len(t))
    avg = z.bank.mean(1)
    common = avg.sum(0).T
    rows = np.column_stack([design(common, t), y])
    basis = features(t)
    known = np.zeros_like(history)
    if carry:
        known += history
    known[:-1, :-1] += np.eye(len(history)-1)*penalty
    pieces = []
    train = np.ones(len(t), bool)
    if side is not None:
        m = np.arange(len(t))
        train = (m//96%2 == side) & (m%96 >= z.guard) & (m%96 < 96-z.guard)
    for j in range(40):
        idx = np.flatnonzero(train & (k//64 == j))
        if len(idx):
            for part in np.split(idx, np.flatnonzero(np.diff(idx)!=1)+1):
                pieces.append((part, gram(rows[part], freq)))
    gain = np.zeros_like(common)
    q = np.zeros((40,4))
    for j in range(40):
        take = np.flatnonzero(k//64 == j)
        if side is not None:
            take = take[take//96%2 != side]
        if not len(take):
            continue
        lo, hi = 64*j-z.guard, 64*(j+1)+z.guard
        normal = known.copy()
        for part, block in pieces:
            if k[part[-1]] < lo or k[part[0]] >= hi:
                normal += block
            else:
                use = part[(k[part] < lo) | (k[part] >= hi)]
                if len(use):
                    normal += gram(rows[use], freq)
        coef = np.linalg.solve(normal[:-1, :-1], normal[:-1, -1])
        gain[take] = basis[take] @ coef.reshape(2, -1).T
        delta = (z.bank[j]-avg[j])[:, :, take].transpose(0,2,1)
        error = y[take] - ((common[take]+delta)*gain[take]).sum(2)
        assert np.all(np.diff(take)==1)
        q[j] = -(abs(white(len(take), freq) @ error.T)**2).sum(0)
    return q, gain


def run():
    t = np.linspace(-3,1,101)
    x = np.pi*.5*1280/4800*t
    np.testing.assert_allclose(features(t) @ features(t).T,
                               np.exp(-.5*(x[:,None]-x)**2), rtol=0, atol=1e-9)
    for clip in clips():
        prior = previous(clip.p, clip.z, clip.freq)
        for carry in (False, True):
            q, g = predict(clip.z, clip.y, clip.freq, prior, carry)
            print('carry',carry,'residual',residuals(clip,g),'result',summarize(clip,q),
                  flush=True)


if __name__ == '__main__':
    run()
