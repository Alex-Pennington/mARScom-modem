# SPDX-License-Identifier: GPL-3.0-or-later
"""Measure the smallest unavoidable score decrease and edit size within a correction cube."""
from moves604co import np, Path, sys, reach


def limits(q, start, t):
    # Work backwards. Every allowed edge removes at least one remaining error.
    radius, drop = {t: 0}, {t: 0.}
    for w in sorted(q, key=lambda v: (v^t).bit_count()):
        if w == t:
            continue
        radius[w] = 41
        drop[w] = float('inf')
        mask = w^t
        e = mask
        while e:
            v, size = w^e, e.bit_count()
            if q[v] > q[w]:
                radius[w] = min(radius[w], max(size, radius[v]))
            if size <= 2:
                drop[w] = min(drop[w], max(q[w]-q[v], drop[v]))
            e = (e-1) & mask
    return radius, drop


def describe(data):
    start, t = int(data['start']), int(data['target'])
    q = dict(zip(data['ids'].tolist(), data['scores'].tolist()))
    radius, drop = limits(q, start, t)
    assert (radius[start] <= 2) == (reach(q, start, t, 2)[0] is not None)
    first = dict(zip(data['steps'][0].tolist(), data['values'][0].tolist()))
    assert first.pop(start) == q[start] and len(first) == 820
    order = sorted(first, key=lambda w: (first[w], w), reverse=True)
    options = [i+1 for i, w in enumerate(order)
               if w in q and q[w] > q[start] and radius[w] <= 2]
    return radius[start], round(drop[start], 9), sum(first[w] > q[start] for w in first), options


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    for p in sorted(Path(sys.argv[1]).glob('co-*.npz')):
        with np.load(p) as data:
            print(p.name, describe(data))
