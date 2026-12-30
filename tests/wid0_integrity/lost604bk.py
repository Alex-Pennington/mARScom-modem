# SPDX-License-Identifier: GPL-3.0-or-later
"""Trace the two unconfirmed high-control windows back to observed digits."""
from windows604bk import Path, sys, np, cached, windows, scores, digits, masked, select


def inspect(c, w, a, b, t):
    masks = windows()
    for name, pool, keep in [('A', a, masks), ('B', b, ~masks)]:
        ref, = np.flatnonzero((pool == t).all(1))
        q = scores(c, w, pool, keep)
        for i in np.flatnonzero(q.argmax(1) != ref):
            k = q[i].argmax()
            winner = pool[k]
            np.testing.assert_array_equal(select(masked(c, keep[i]), w, pool), winner)
            d, e = digits(np.stack([t, winner]))
            print(name, i, np.flatnonzero(winner != t).tolist(),
                  'visible', np.flatnonzero((d != e) & keep[i]).tolist(),
                  'hidden', int(((d != e) & ~keep[i]).sum()),
                  'rivals', int((q[i] > q[i, ref]).sum()))
            for m in (keep[i], ~keep[i], np.ones(40, bool)):
                r, v = scores(c, w, np.stack([t, winner]), m[None])[0]
                print(float(v-r), end=' ')
            print()


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    for s, j, level, *args in cached(Path(sys.argv[1])):
        if (s, j, level) == (29126415, 0, 8):
            inspect(*args)
