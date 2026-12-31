# SPDX-License-Identifier: GPL-3.0-or-later
"""Freeze a proposal-independent common view per digit before counting votes."""
from fractions import Fraction
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np

import shared604iy as common

c = common.c


def agreement(view):
    if (view.ndim != 2 or view.shape[1] != 80 or not len(view)
            or not np.isfinite(view).all()):
        raise ValueError('invalid training paths')
    scores = []
    for pair in c.ORDER.reshape(40, 2):
        obs = view[:, pair]
        # One exact scale for each group of both bits across all paths.
        values = np.array(c.vote.depth.integers(obs.flat), object).reshape(-1, 2)
        den = abs(values).sum()
        scores.append(Fraction(abs(values.sum(axis=0)).sum(), den) if den else Fraction(0))
    return scores


def choose(raw, full):
    if raw.shape != full.shape:
        raise ValueError('misaligned views')
    a, b = agreement(raw), agreement(full)
    return np.array([y > x for x, y in zip(a, b)]), sum(x == y for x, y in zip(a, b))


def analyze(old, new, truth):
    _, _, old_leader = c.vote.tally(old)
    counts, states, leader = c.vote.tally(new)
    old_hits = {i for i, (w, _) in enumerate(old) if w == truth}
    hits = {i for i, (w, _) in enumerate(new) if w == truth}
    rank = 1+sum(n > len(hits) for n in counts.values())
    top = max(counts.values())
    return (len(old_hits), len(hits-old_hits), len(old_hits-hits), len(hits), rank,
            top, None if leader is None else len(states[leader]),
            None if leader is None else (truth ^ leader).bit_count(),
            leader is not None and leader == old_leader)


def measure(seed, out, log, fetch, solve):
    for w, truth, _, _, _, full, _, raw in c.vote.paired(seed, out, log):
        mask, ties = choose(raw, full)
        data = np.where(mask[common.x.reach.cube.WIRE], full, raw)
        new = solve(w, data)
        old = fetch(w, c.vote.switched(full, raw))
        if c.vote.evaluate(old, truth) != c.vote.EXPECTED[seed][0][w][0]:
            raise ValueError('unmatched cut votes')
        yield w, (int(mask.sum()), ties, *analyze(old, new, truth))


# Compensated digits, tied digits, old truth, added, lost, new truth, rank,
# leader support, states, bit errors and whether the cut leader was retained.
EXPECTED = {(40126412, 8): (22, 4, 2, 0, 2, 0, 223, 175, 60, 28, True),
            (40126433, 2): (9, 8, 968, 154, 17, 1105, 1, 1105, 64, 0, True),
            (40126433, 5): (21, 2, 75, 20, 23, 72, 3, 298, 63, 20, True),
            (4803671, 6): (6, 16, 1084, 53, 1, 1136, 1, 1136, 64, 0, True),
            (4909157, 3): (7, 15, 337, 330, 9, 658, 1, 658, 64, 0, False)}


def report(seed, out, log, fetch, solve):
    seen = set()
    for w, result in measure(seed, out, log, fetch, solve):
        if w in seen or result != EXPECTED[seed, w]:
            raise ValueError('unexpected comparison')
        seen.add(w)
        print('Coherence', seed, w, result)
    if seen != set(c.vote.EXPECTED[seed][0]):
        raise ValueError('incomplete comparison')


if __name__ == '__main__':
    with TemporaryDirectory() as tmp:
        c.gap.reproduce(Path(tmp), lambda s, o, l, f: report(s, o, l, f, f))
