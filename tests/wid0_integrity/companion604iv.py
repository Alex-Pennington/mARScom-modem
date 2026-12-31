# SPDX-License-Identifier: GPL-3.0-or-later
"""Rank fixed switched proposals. A bit chooses only how its companion is scored."""
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np

import gap604is as gap
from blend604in import signs

vote = gap.vote
# n -> 11*n mod 80 is deinterleaved to transmitted order. Invert that mapping.
ORDER = np.arange(80)*51 % 80


def totals(raw, full):
    """Accumulate four signed scores for every digit position on one exact scale."""
    if raw.shape != full.shape or raw.ndim != 2 or raw.shape[1] != 80 or not len(raw):
        raise ValueError('missing or unpaired observations')
    if not np.isfinite([raw, full]).all():
        raise ValueError('nonfinite observations')
    # All denominators are powers of two. Keep one scale across paths and views.
    ratios = [float(x).as_integer_ratio() for m in (raw, full) for x in m[:, ORDER].flat]
    scale = max(q for _, q in ratios)
    a, b = np.asarray([p*(scale//q) for p, q in ratios], dtype=object).reshape(2, -1, 40, 2)
    table = np.empty((40, 4, 4), dtype=object)
    for digit in range(4):
        s = np.array([1-2*(digit//2), 1-2*(digit % 2)], dtype=object)
        x, y = a*s, b*s
        # Compare the other signed bit. An exact tie chooses the half-sum.
        u, v = x[..., ::-1], y[..., ::-1]
        paired = np.where(u > v, 2*x, np.where(v > u, 2*y, x+y))
        for j, z in enumerate((2*x, 2*y, x+y, paired)):
            table[:, digit, j] = z.sum(axis=(0, 2))
    return table, scale


def score(words, table):
    if not words or len(words) != len(set(words)) or min(words) < 0 or max(words) >= 1 << 40:
        raise ValueError('invalid proposals')
    bits = (1-signs(words)[:, ORDER])//2
    labels = 2*bits[:, ::2]+bits[:, 1::2]
    return table[np.arange(40), labels].sum(axis=1)


def summarize(words, scores, truth):
    target = words.index(truth)
    out = []
    for col in scores.T:
        ranks = sorted(range(len(words)), key=col.__getitem__, reverse=True)
        top = col[ranks[0]]
        edges = tuple(sorted((v ^ truth).bit_count() for i, v in enumerate(words) if col[i] == top))
        out.append((1+sum(x > col[target] for x in col), edges))
    return tuple(out)


def measure(seed, out, log, fetch):
    for word, truth, _, _, cw, full, rw, raw in vote.paired(seed, out, log):
        rows = fetch(word, vote.switched(full, raw))
        votes, _, _ = vote.tally(rows)
        words = sorted(votes)
        table, scale = totals(raw, full)
        scores = score(words, table)
        if not all(z == (x+y)//2 for x, y, z, _ in scores):
            raise ValueError('mean inconsistent')
        if vote.evaluate(rows, truth) != vote.EXPECTED[seed][0][word][0]:
            raise ValueError('unmatched list')
        yield word, summarize(words, scores, truth), words, scores, truth, scale


# Truth ranks, unique leader errors, common strict dominators.
EXPECTED = {(40126412, 8): ((127, 218, 198, 166), (21, 21, 21, 28), 101),
            (40126433, 2): ((1, 1, 1, 1), (0, 0, 0, 0), 0),
            (40126433, 5): ((6, 4, 5, 4), (20, 20, 20, 20), 2),
            (4803671, 6): ((1, 1, 1, 1), (0, 0, 0, 0), 0),
            (4909157, 3): ((1, 2, 1, 1), (0, 23, 0, 0), 0)}


def inspect(seed, out, log, fetch):
    seen = set()
    for word, result, words, scores, truth, _ in measure(seed, out, log, fetch):
        ranks, errors, count = EXPECTED[seed, word]
        dominant = int((scores > scores[words.index(truth)]).all(axis=1).sum())
        if (result != tuple((r, (e,)) for r, e in zip(ranks, errors, strict=True))
                or dominant != count or word in seen):
            raise ValueError('changed scores, ties or dominance')
        seen.add(word)
        print(seed, word, len(words), ranks, errors, dominant)
    if seen != set(vote.EXPECTED[seed][0]):
        raise ValueError('missing word')


if __name__ == '__main__':
    with TemporaryDirectory() as tmp:
        gap.reproduce(Path(tmp), inspect)
