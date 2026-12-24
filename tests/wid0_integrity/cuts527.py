# SPDX-License-Identifier: GPL-3.0-or-later
"""Exact best closed-path score at each of 40 cyclic trellis boundaries."""
import numpy as np
from fold527 import read, targets, controls, candidates
from list514 import outputs


def branch_scores(soft):
    ll = soft[np.arange(80) * 11 % 80].reshape(40, 2)
    signs = 1 - 2 * np.array(outputs(np.arange(128)))
    return (ll @ signs).reshape(40, 64, 2)


def best_closed(branch):
    # A prefix and suffix must meet at the same original starting state.
    # Rows index that original state, columns the state at the current cut.
    states = np.arange(64)
    bit = states & 1
    lo, hi = states >> 1, (states >> 1) + 32
    initial = np.full((64, 64), -np.inf)
    np.fill_diagonal(initial, 0.)
    left = [initial]
    for cost in branch:
        left.append(np.maximum(left[-1][:, lo] + cost[lo, bit],
                               left[-1][:, hi] + cost[hi, bit]))
    right = initial
    best = np.empty((40, 64))
    successor = 2 * states % 64
    for j in reversed(range(40)):
        right = np.maximum(right[:, successor] + branch[j, :, 0],
                           right[:, successor + 1] + branch[j, :, 1])
        best[j] = (left[j] + right).max(axis=0)
    np.testing.assert_allclose(best[0], np.diag(left[-1]), atol=1e-9, rtol=0)
    np.testing.assert_allclose(best.max(axis=1), best.max(), atol=1e-9, rtol=0)
    return best


def support(soft, words, verify=False):
    branch = branch_scores(soft)
    best = best_closed(branch)
    bits = (words[:, None] >> np.arange(40)) & 1
    states = sum(np.roll(bits, k + 1, axis=1) << k for k in range(6))
    score = branch[np.arange(40), states, bits].sum(1)
    slack = best[np.arange(40), states] - score[:, None]
    tolerance = 1e-10 * max(1., np.max(np.abs(best)))
    assert np.min(slack) >= -tolerance
    if verify:
        for j in [7, 21, 39]:
            rotated = np.roll(branch, -j, axis=0)
            np.testing.assert_allclose(best_closed(rotated)[0], best[j], atol=tolerance, rtol=0)
    return slack <= tolerance, score, states


def inspect(seed, index):
    z = read(seed, index)
    lists, w, _, pos = candidates(z)
    leader, score, state = support(z.soft[1], w, verify=True)
    assert set(w[leader[:, 0]]) == set(lists[1, :, 0])
    assert int(w[np.argmax(score)]) == z.initial
    # Test robustness of the shared-state observation at every cut.
    count = leader.sum(1)
    votes = count[:8]
    chosen = int(np.argmax(votes)) if votes.max() else None
    output = int(w[chosen]) if chosen is not None else z.stock
    print(seed, index, 'same state', int(np.sum(state[0] == state[1])),
          'votes', votes, 'errors', [(int(v) ^ z.truth).bit_count() for v in w[:8]],
          'stock, selection', (z.stock ^ z.truth).bit_count(), (output ^ z.truth).bit_count(),
          'state leader votes', count[pos], flush=True)


if __name__ == '__main__':
    for case in targets + controls:
        inspect(*case)
