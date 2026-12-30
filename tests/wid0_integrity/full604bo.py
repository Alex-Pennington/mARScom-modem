# SPDX-License-Identifier: GPL-3.0-or-later
"""Remove the split and test the complete Hamming ball through radius two."""
from itertools import combinations
from windows604bk import np, Path, sys, features, cached
from phase604bf import direct


def ball(t):
    order = [(i,) for i in range(40)]+list(combinations(range(40), 2))
    rows = np.tile(t, (len(order), 1))
    for row, indices in zip(rows, order):
        row[list(indices)] ^= 1
    assert len(np.unique(rows, axis=0)) == 820
    return rows


def compare(c, w, t):
    pool = ball(t)
    ref = direct(c, t)
    scale = ref[:15].mean()
    q = (features(c, pool)-ref)@w/scale
    assert np.abs(q).min() > 1e-10
    result = []
    for block in (slice(0,40), slice(40,None)):
        margin = q[block]
        pos = margin.argmax()
        winner = pool[block][pos]
        delta = (direct(c, winner)-ref)@w/scale
        assert abs(delta-margin[pos]) < 1e-10
        result.append((int((margin > 0).sum()), round(float(delta), 7),
                       np.flatnonzero(winner != t).tolist()))
    return result


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    for s, j, level, c, w, a, b, t in cached(Path(sys.argv[1])):
        print(s, j, level, *compare(c, w, t), flush=True)
