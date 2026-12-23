# SPDX-License-Identifier: GPL-3.0-or-later
"""Test correlated noise as a cause of group dependence. Apply the
previously fixed causal transform to all three mode templates and the
data before guarded folds. Keep the original raw shortlist and timing."""
from predict517 import capture, inputs, shift, offsets, rank, words, modes, np, read, digits
from phase517 import last, other, draw, repair, phases
from train516 import held
from cross513 import fit, original, grid, first, apply, rms


def audit(t, W):
    z, adj = capture(t, 7)
    v = inputs(z)
    bank = shift(v)
    bins = np.searchsorted(v.lo, np.arange(v.count), side='right')-1
    # Short outermost intervals are wider than the FIR support too.
    assert np.bincount(bins).min() >= len(W)
    bits, _, corr, used = read(t, 7)
    stock = digits(bits)[1]
    y = apply(v.y[1], W)
    for k in offsets(v, adj, bank)[1:]:
        A = bank(k)
        raw = rank(v, A, lambda x: x)[0]
        order = np.argsort(-raw)[:16]
        scores, _, penalty = rank(v, A, lambda x: apply(x, W))
        wave = words(v)[order] @ A
        X = np.stack([apply(wave*mode, W) for mode in modes(v)], axis=2)
        H = X.conj().transpose(0, 2, 1)
        b = H @ y
        gains = np.linalg.solve(H @ X + penalty*np.eye(3), b[..., None])
        full = (b.conj()*gains[..., 0]).real.sum(1)/np.vdot(y, y).real
        assert np.max(abs(full-scores[order])) < 1e-10
        guarded = np.array([phases(X, y, bins, penalty, j)[:, -1].sum(0) for j in range(4)])
        j = order[guarded.mean(0).argmax()]
        print(t[2], round(float(k), 5), 'white full errors', int(z.errors[scores.argmax()]),
              'guarded ranks', (guarded.argmax(1)+1).tolist(),
              'gap12', (guarded[:, 0]-guarded[:, 1]).round(4).tolist(),
              'average errors', int(z.errors[j]), 'confirmation',
              round(held(corr, used, stock, v.d[j])[1], 5), flush=True)
    # Known synthetic noise components are an audit only.
    noise = (z.y[1]-z.y[3])[None, :]
    print(t[2], 'lag RMS', rms(noise), rms(apply(noise, W)), flush=True)


if __name__ == '__main__':
    W = fit(original(grid(first))[:8])
    for key in (last, other, draw, repair):
        audit(key, W)
