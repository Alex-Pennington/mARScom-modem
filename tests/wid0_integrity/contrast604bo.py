# SPDX-License-Identifier: GPL-3.0-or-later
"""Explain the three local reversals and compare the identical edits at +8."""
from full604bo import np, Path, sys, cached, ball, features, direct
from lags604bh import terms
from list514 import digits


def analyze(c, w, a, b, t, rivals):
    scale = direct(c, t)[:15].mean()
    delta = (features(c, rivals)-direct(c,t))@w/scale
    table = terms(c, np.vstack([t, rivals]), w)
    diff = (table[1:]-table[0])/scale
    np.testing.assert_allclose(delta, diff.sum(1), atol=1e-12)
    for v, margin, row in zip(rivals, delta, diff):
        print('edit', np.flatnonzero(t != v).tolist(), 'digits',
              int((digits(t[None]) != digits(v[None])).sum()),
              'listed', [int((x == v).all(1).sum()) for x in (a, b)],
              'margin, energy, phase', np.round([margin, row[0], row[1:].sum()], 7).tolist())
    if len(rivals) == 3:
        # Nonadditivity comes from changed coded digits or their pair terms.
        assert np.array_equal(rivals[0] ^ rivals[1] ^ t, rivals[2])
        print('interaction', float(delta[2]-delta[0]-delta[1]))


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    for s, j, level, c, w, a, b, t in cached(Path(sys.argv[1])):
        if (s, j) != (29126415, 4):
            continue
        if level == -3:
            ref = t.copy()
            pool = ball(t)
            rivals = pool[(features(c, pool)-direct(c,t))@w > 0]
            assert len(rivals) == 3
        np.testing.assert_array_equal(ref, t)
        print(level)
        analyze(c, w, a, b, t, rivals)
