# SPDX-License-Identifier: GPL-3.0-or-later
"""Counterfactual training labels. Never used to select receiver outputs."""
from itertools import combinations
from pathlib import Path
import sys

import numpy as np

from labels604ao import RANKS, rescore
from list514 import digits, outputs
from best604ap import best


def scores(c, u, teachers, drop=None):
    """Each row of teachers provides one set of 40 digit decisions."""
    pos = np.arange(40)
    weights = np.maximum(0, 9 - abs(pos[:, None] - pos))
    np.fill_diagonal(weights, 0)
    weights = np.broadcast_to(weights, (len(teachers), 40, 40)).copy()
    if drop is not None:
        weights[np.arange(len(teachers)), :, drop] = 0
    z = c[pos, :, teachers]
    gain = (weights @ z) / weights.sum(axis=2, keepdims=True)
    a, b, d, e = np.einsum('ijf,bij->bif', c, (gain*u).conj(),
                            optimize=True).real.transpose(2, 0, 1)
    return np.stack((np.maximum(a, b)-np.maximum(d, e),
                     np.maximum(a, d)-np.maximum(b, e)), axis=2).reshape(-1, 80)


def ranks(bits, soft, width=24):
    """Capped rank among closed paths with the reference initial state."""
    if len(soft) > 64:
        return np.concatenate([ranks(bits, soft[i:i+64], width)
                               for i in range(0, len(soft), 64)])
    ll = soft[:, np.arange(80)*11 % 80].reshape(-1, 40, 2)
    init = int(bits[-6:] @ (1 << np.arange(5, -1, -1)))
    state = np.arange(64)
    pred = (state[:, None] >> 1) + [0, 32]
    reg = 2*pred + (state[:, None] & 1)
    signs = 1 - 2*np.array(outputs(np.arange(128)))
    costs = ll @ signs
    truth = sum(np.roll(bits, k) << k for k in range(7))
    target = costs[:, np.arange(40), truth].sum(axis=1)
    top = np.full((len(ll), 64, width+1), -np.inf)
    top[:, init, 0] = 0.
    for j in range(40):
        z = top[:, pred, :] + costs[:, j, reg, None]
        top = np.partition(z.reshape(len(ll), 64, -1), -width-1, axis=2)[:, :, -width-1:]
    diff = top[:, init] - target[:, None]
    eps = 1e-11*abs(soft).sum(axis=1, keepdims=True)
    ahead = (diff > eps).sum(axis=1)
    ties = (abs(diff) <= eps).sum(axis=1)
    assert np.all((ahead > width) | (ties == 1))
    return np.minimum(width+1, ahead+1)


def grade(t, soft):
    r = ranks(t, soft)
    win = [i for i in np.flatnonzero(r == 1) if np.array_equal(best(soft[i]), t)]
    return [len(r), int((r <= 24).sum()), int((r == 1).sum()), len(win),
            int(r.min())]


def read(d, seed, level, j, arm=0):
    with np.load(d/f'{seed}-{level}-{j}-{arm}.npz', allow_pickle=False) as z:
        c, u, t, first = [z[k] for k in ('corr', 'used', 'bits', 'labels')]
        np.testing.assert_array_equal(z['scores'], rescore(c, u, first))
    return c, u, t, first, digits(t[None])[0]


def report(d):
    for (seed, j), expected in RANKS.items():
        for level in (-3, 8):
            c, u, t, first, ref = read(d, seed, level, j)
            base = scores(c, u, np.stack((first, ref)))
            for v, labels in zip(base, (first, ref)):
                np.testing.assert_allclose(v, rescore(c, u, labels), atol=1e-10)
            assert ranks(t, base)[0] == (min(25, expected[0]) if level < 0 else 1)
            if level > 0:
                np.testing.assert_array_equal(t, low)
                np.testing.assert_array_equal(first, ref)
                assert grade(t, base) == [2, 2, 2, 2, 1]
                continue
            low = t.copy()
            print(seed, j, 'first, full', ranks(t, base).tolist(), grade(t, base[1:]))
            wrong = np.flatnonzero(first != ref)
            for n in (1, 2):
                idx = np.array(list(combinations(wrong, n)))
                teachers = np.tile(first, (len(idx), 1))
                teachers[np.arange(len(idx))[:, None], idx] = ref[idx]
                v = scores(c, u, teachers)
                np.testing.assert_allclose(v[0], rescore(c, u, teachers[0]), atol=1e-10)
                print(n, grade(t, v), flush=True)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    report(Path(sys.argv[1]))
