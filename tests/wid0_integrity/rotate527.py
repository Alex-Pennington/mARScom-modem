# SPDX-License-Identifier: GPL-3.0-or-later
"""Change the trellis boundary only. Hold the waveform shortlist and lock fixed.
Recompute the refined top-24 scores for every represented start at every cut."""
from collections import Counter
import numpy as np
from cuts527 import support, branch_scores
from fold527 import targets, controls, read, candidates


def ranks_at_cuts(soft, words):
    branch = branch_scores(soft)
    leaders, score, states = support(soft, words)
    width = 24
    state = np.arange(64)
    predecessor = state >> 1
    labels = state & 1
    ranks = np.empty(states.shape, int)
    tolerance = 1e-10 * max(1., abs(score).max())
    for cut in range(40):
        starts, mapping = np.unique(states[:, cut], return_inverse=True)
        row = np.arange(len(starts))
        top = np.full((len(starts), 64, width), -np.inf)
        top[row, starts, 0] = 0.
        for cost in np.roll(branch, -cut, axis=0):
            incoming = np.concatenate([
                top[:, prev] + cost[prev, labels][None, :, None]
                for prev in (predecessor, predecessor + 32)
            ], axis=2)
            top = np.partition(incoming, width, axis=2)[:, :, width:]
        scores = top[row, starts][mapping]
        ahead = (scores > score[:, None] + tolerance).sum(axis=1)
        equal = (abs(scores - score[:, None]) <= tolerance).sum(axis=1)
        # A boundary tie would require the native stable ordering.
        assert np.all(equal == (ahead < width))
        ranks[:, cut] = ahead + 1
    np.testing.assert_array_equal(ranks == 1, leaders)
    return ranks, states


def select(ranks, states):
    pos = np.flatnonzero(ranks == 1)
    if not pos.size:
        return 'fallback', None
    first = int(pos[0])
    if first == 0:
        return 'agreement', first
    if (first >= 2 and np.all(ranks[:first] <= 24)
            and np.all(states[:first] == states[0]) and states[first] != states[0]):
        return 'exception', first
    return 'fallback', None


def inspect(seed, index):
    z = read(seed, index)
    lists, w, _, pos = candidates(z)
    ranks, states = ranks_at_cuts(z.soft[1], w[:8])
    for i, word in enumerate(w[:8]):
        idx = np.flatnonzero(lists[1, states[i, 0]] == word)
        assert ranks[i, 0] == (idx.item() + 1 if idx.size else 25)
    assert np.count_nonzero(ranks[:min(pos, 8), 0] == 1) == 0
    outcomes = Counter()
    for cut in range(40):
        rule, choice = select(ranks[:, cut], states[:, cut])
        word = z.stock if choice is None else int(w[choice])
        outcomes[rule, (word ^ z.truth).bit_count()] += 1
    print(seed, index, 'native', select(ranks[:, 0], states[:, 0]), 'stock',
          (z.stock ^ z.truth).bit_count(), 'outcomes', dict(outcomes), flush=True)


if __name__ == '__main__':
    for case in targets + controls:
        inspect(*case)
