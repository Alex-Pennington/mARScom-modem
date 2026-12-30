# SPDX-License-Identifier: GPL-3.0-or-later
"""Require the same rival on both taps. Bound all common convex mixtures."""
from confirm604en import Path, sys, np, digits, encoded, components, cases, margins

EPS = 1e-9


def gaps(c, words, teacher):
    labels = digits((words[:, None] >> np.arange(40)) & 1)
    scores = components(c, encoded(teacher))[:, np.arange(40), labels].sum(2)
    i, = np.flatnonzero(words == teacher)
    g = (scores[:, i, None] - scores[:, words != teacher]).T
    np.testing.assert_allclose(g.min(0), margins(c, words, teacher), atol=1e-9)
    return g


def interval(g):
    # Normalize to weights a and 1-a. Strict endpoints except for the
    # physical domain [0, 1], intersected separately.
    assert np.isfinite(g).all() and g.shape[1] == 2
    slope = g[:, 0] - g[:, 1]
    if np.any((slope == 0) & (g[:, 1] <= EPS)):
        return np.inf, -np.inf
    rhs = EPS - g[:, 1]
    pos, neg = slope > 0, slope < 0
    return (float(np.max(rhs[pos]/slope[pos], initial=-np.inf)),
            float(np.min(rhs[neg]/slope[neg], initial=np.inf)))


def witness(rows):
    # Membership can change only at a boundary. Test ties and interiors.
    edges = sorted({0., 1.} | {x for _, (l, h) in rows for x in (l, h) if 0 < x < 1})
    for a in edges + [(x+y)/2 for x, y in zip(edges, edges[1:])]:
        if all((l < a < h) == ok for ok, (l, h) in rows):
            return a
    return None


def report(d):
    rows, tally = [], []
    for key, c, words, w, t in cases(d):
        g = gaps(c, words, w)
        bounds = interval(g)
        margin = float(g.sum(1).min())
        ok = margin > 2*EPS
        assert ok == (bounds[0] < .5 < bounds[1])
        rows.append((w == t, bounds))
        tally.append((w == t, ok))
        print(*key, (w^t).bit_count(), 'same worst', len(set(g.argmin(0))) == 1,
              'joint', margin, 'both beat', int((g < -EPS).all(1).sum()), bounds)
    assert len(rows) == 10 and sum(t for t, _ in tally) == 7
    for truth in (True, False):
        group = [yes for correct, yes in tally if correct == truth]
        print('exact', truth, 'confirmed', sum(group), 'of', len(group))
    print('witness', witness(rows))


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    report(Path(sys.argv[1]))
