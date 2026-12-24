# SPDX-License-Identifier: GPL-3.0-or-later
"""Withhold native-confirmed edits if unpenalized fitting reverses
the original winner at either timing within the original top 16."""
import numpy as np
from predict517 import panel, capture, read, inputs, shift, offsets, rank, words, modes
from phase517 import repair
from train516 import digits, held, rake
from gate516 import unpack


def duel(v, A):
    s, _, _ = rank(v, A, lambda x: x)
    order = np.argsort(-s)[:16]
    wave = words(v)[order] @ A
    phi = modes(v)
    residuals = []
    for row in wave:
        design = (phi*row).T
        _, residual, dimension, _ = np.linalg.lstsq(design, v.y[1], rcond=None)
        assert dimension == 3
        residuals.append(residual.item())
    losses = np.asarray(residuals)/np.vdot(v.y[1], v.y[1]).real
    return int(order[0]), float(losses[1:].min()-losses[0])


def decide(v, adj, native):
    bits, soft, corr, used = native
    first, stock = digits(bits)
    assert np.max(abs(rake(corr, used, first)-soft[1])) < 1e-10
    bank = shift(v)
    results = [duel(v, bank(k)) for k in offsets(v, adj, bank)[1:]]
    a, b = (r[0] for r in results)
    gaps = [r[1] for r in results]
    if a != b:
        return None, 'split', gaps
    if np.array_equal(stock, v.d[a]):
        return None, 'stock', gaps
    native_margin = held(corr, used, stock, v.d[a])[1]
    if native_margin <= 0:
        return a, 'base veto', gaps
    return a, 'accept' if min(gaps) > 0 else 'ridge veto', gaps


def select(v, adj, native):
    j, label, gaps = decide(v, adj, native)
    if j is None:
        return None, label
    print('LS margins', np.round(gaps, 8).tolist(), flush=True)
    return unpack(v.d[j]), label


if __name__ == '__main__':
    for t, i in panel+[(repair, 7)]:
        z, adj = capture(t, i)
        j, label, gaps = decide(inputs(z), adj, read(t, i))
        print(t[0], t[2], i, int(z.errors[z.ini]), label,
              int(z.errors[j]) if j is not None else '-', np.round(gaps, 8).tolist(), flush=True)
