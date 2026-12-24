# SPDX-License-Identifier: GPL-3.0-or-later
"""Guarded comparisons at a fixed receiver lock. Synthetic scratch only."""
import numpy as np
from audit525 import passes, read, matrix
from trend526 import profile, basis

targets = [(5260301, 1), (5260101, 1), (4701030, 1)]
controls = [(5250108, 1), (5240504, 1), (5260102, 6), (5240502, 1),
            (5250109, 1), (4700985, 6), (5260105, 6), (4710365, 0)]


def candidates(z):
    lists = np.array(passes(z)).reshape(2, 64, 24)
    # Reconstruct tail-biting start state in shift-register order.
    states = sum(((lists >> (39 - bit)) & 1) << bit for bit in range(6))
    assert np.all(states == np.arange(64)[None, :, None])
    words = np.unique(z.ranked[:, 0].astype(np.int64))
    values = profile(z, words, z.y[1:2])[0]
    order = np.argsort(-values)
    leaders = lists[1, :, 0]
    position = np.flatnonzero(np.isin(words[order], leaders))[0]
    assert np.all(np.diff(values[order[:max(4, position + 2)]]) < 0)
    return lists, words[order], values[order], int(position)


def split(z, guard=32, groups=4):
    sample = np.arange(z.y.shape[1]) + z.start
    assert sample.min() >= 0 and sample.max() < 2560
    for group in range(groups):
        intervals = np.arange(group, 40, groups)
        test = (sample // 64) % groups == group
        train = np.ones(len(sample), dtype=bool)
        for j in intervals:
            train &= (sample < j * 64 - guard) | (sample >= (j + 1) * 64 + guard)
        assert train.any() and test.any() and not np.any(train & test)
        assert not np.any(train & (np.convolve(test.astype(int), np.ones(2 * guard + 1), 'same') > 0))
        yield train, test


def residuals(z, words, guard=32, groups=4):
    y = z.y[1]
    time = (np.arange(len(y)) + z.start + .5) / 1280 - 1
    design = np.stack([matrix(z, w)[:, 0, None] * basis(time) for w in words])
    errors = np.zeros((len(words), len(y)), complex)
    losses = []
    visits = np.zeros(len(y), int)
    for train, test in split(z, guard, groups):
        visits[test] += 1
        for j, A in enumerate(design):
            coeff, _, rank, _ = np.linalg.lstsq(A[train], y[train], rcond=None)
            assert rank == 3
            errors[j, test] = y[test] - A[test] @ coeff
            # Independent basis and QR check on each held-out prediction.
            B = A[:, :1] * np.vander(time, 3)
            Q, R = np.linalg.qr(B[train])
            fit = B[test] @ np.linalg.solve(R, Q.conj().T @ y[train])
            np.testing.assert_allclose(errors[j, test], y[test] - fit, atol=1e-10, rtol=0)
        losses.append((abs(errors[:, test]) ** 2).sum(1))
    assert np.all(visits == 1)
    return np.asarray(losses).T / np.vdot(y, y).real, errors


def inspect(seed, block):
    z = read(seed, block)
    lists, words, score, pos = candidates(z)
    if (seed, block) in targets:
        assert pos == 2
    # Compare with two best other words, including on positive controls.
    trio = words[[pos] + [i for i in range(3) if i != pos][:2]]
    losses, _ = residuals(z, trio)
    delta = 1000 * (losses[1:] - losses[0])
    accept = bool(np.all(delta.sum(1) > 0))
    print(seed, block, 'position', pos + 1, 'accept', accept,
          'delta', delta.sum(1).round(5), 'errors stock, leader, rivals',
          [(int(w) ^ z.truth).bit_count() for w in (z.stock, *trio)], flush=True)
    if (seed, block) in targets:
        for w in trio:
            print('state, rank in pass', [tuple((int(state), int(rank + 1))
                  for state, rank in np.argwhere(p == w)) for p in lists])
        print('folds', delta.round(5), 'full rival leads',
              np.round((score[:2] - score[pos]) * 1000 / np.vdot(z.y[1], z.y[1]).real, 5))


if __name__ == '__main__':
    for item in targets + controls:
        inspect(*item)
