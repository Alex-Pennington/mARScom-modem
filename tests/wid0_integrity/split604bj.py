# SPDX-License-Identifier: GPL-3.0-or-later
"""Separate scoring samples while keeping each complete phase list fixed."""
from shared604bi import Path, sys, np, data, blind, proposals, rivals, solve, features
from phase604bf import direct


def masked(c, keep):
    assert keep.shape == (40,) and keep.dtype == bool
    return np.where(keep[:, None, None], c, 0)


def select(c, w, words):
    scores = features(c, words)@w
    pos = int(scores.argmax())
    np.testing.assert_allclose(direct(c, words[pos])@w, scores[pos], atol=1e-12, rtol=1e-12)
    top = np.isclose(scores, scores[pos], rtol=1e-12, atol=1e-12)
    return words[pos] if top.sum() == 1 else None


def agreed(a, b):
    return a is not None and b is not None and np.array_equal(a, b)


def evaluate(c, w, a, b, keep):
    x, y = masked(c, keep), masked(c, ~keep)
    np.testing.assert_array_equal(x+y, c)
    left, right = [[select(z, w, words) for z in (c, x, y)] for words in (a, b)]
    return [(left[i], right[j]) for i, j in ((0, 0), (1, 2), (2, 1))]


def grade(pairs, t):
    def err(word):
        return None if word is None else int((word != t).sum())
    return [(err(x), err(y), agreed(x, y)) for x, y in pairs]


def fitted(folder):
    rows = list(data(folder))
    fit = [rivals(c, blind(c, u), t)[0] for _, _, c, u, _, t in rows[:3]]
    _, w, _, hi = solve(np.vstack(fit))
    assert abs(hi+0.0895025413) < 1e-6
    return rows, w


def cases(folder):
    rows, w = fitted(folder)
    for seed, j, c, u, words, t in rows:
        a, b = [proposals(c, u, v, 24) for v in words[:2]]
        yield seed, j, c, w, a, b, t


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    for seed, j, c, w, a, b, t in cases(Path(sys.argv[1])):
        pairs = evaluate(c, w, a, b, np.arange(40) % 2 == 0)
        print(seed, j, *grade(pairs, t), flush=True)
