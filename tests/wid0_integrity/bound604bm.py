# SPDX-License-Identifier: GPL-3.0-or-later
"""Bound a changed digit's advantage for every half containing it."""
from neighbors604bl import np, sys, Path, cached, digits, value, masked


def effects(c, w, labels, i, d):
    a, b = c[i, :, labels[i]], c[i, :, d]
    base = (np.abs(b)**2-np.abs(a)**2)@w[:15]
    lag = np.abs(np.arange(len(c))-i)
    coeff = np.where((lag > 0) & (lag <= 8), (9-lag)/36, 0)
    z = c[np.arange(len(c)), :, labels]
    parts = ((b-a)*z.conj()).real@w[15:]*coeff
    return base, parts


def minimum(parts, i, size):
    assert 1 <= size <= len(parts)
    keep = np.zeros(len(parts), bool)
    keep[i] = True
    order = np.argsort(parts, kind='stable')
    keep[order[order != i][:size-1]] = True
    assert keep.sum() == size
    return keep


def bounds(c, w, labels):
    for i, old in enumerate(labels):
        for d in range(4):
            if d == old:
                continue
            base, parts = effects(c, w, labels, i, d)
            keep = minimum(parts, i, 20)
            advantage = base+parts[keep].sum()
            other = labels.copy()
            other[i] = d
            z = masked(c, keep)
            assert abs(value(z, w, other)-value(z, w, labels)-advantage) < 1e-8
            yield float(advantage), i, d


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    for s, j, level, c, w, a, b, t in cached(Path(sys.argv[1])):
        rows = list(bounds(c, w, digits(t[None])[0]))
        assert len(rows) == 120 and min(abs(v) for v, _, _ in rows) > 1e-8
        hits = [i for v, i, d in rows if v > 0]
        print(s, j, level, len(hits), sorted(set(hits)), max(rows))
