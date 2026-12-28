"""Bound the gain step needed for exact slicing, then challenge a wider step."""
from pathlib import Path
import sys
import numpy as np
from omit716 import G, I, PRIOR, COST, intervals, cases, nearest, points, split, tally
from path715 import trace


def bound(q, y, ref):
    lo, hi = intervals(q, y, ref)
    low = np.maximum(G[0], 1/hi)
    high = np.minimum(G[-1], 1/np.maximum(lo, 1e-12))
    assert (low < high).all()
    # For all i,j a step limit s implies low[i] - high[j] <= s |i-j|.
    d = abs(np.arange(len(y))[:, None]-np.arange(len(y)))
    for lower, upper in [(low, high), (np.ceil(low*100)/100, np.floor(high*100)/100)]:
        ratios = (lower[:, None]-upper)/np.maximum(d, 1)
        i, j = np.unravel_index(ratios.argmax(), ratios.shape)
        print('bound', i, j, lower[i], upper[j], ratios[i, j])
        assert (i, j) == (87, 88) and ratios[i, j] > .03
    # A witness at four grid steps, built from the lower constraints only.
    idx = np.max(np.ceil(low*100).astype(int)[:, None]-4*d, axis=0)
    assert np.max(abs(np.diff(idx))) <= 4
    assert np.all((idx >= 50) & (idx <= 120))
    assert np.array_equal(nearest(q, y/(idx/100)), ref)


def fit(q, y, step):
    penalty = np.where(abs(I[:, None]-I) <= step, 4*(G[:, None]-G)**2, np.inf)
    if step == 2:
        assert np.array_equal(penalty, COST)
    cost = np.min(abs(y[:, None, None]-G[:, None]*q)**2, axis=2)+PRIOR
    best = cost[0]
    back = []
    for row in cost[1:]:
        v = penalty+best
        back.append(v.argmin(axis=1))
        best = v.min(axis=1)+row
    path = [best.argmin()]
    for prev in reversed(back):
        path.append(prev[path[-1]])
    g = G[path[::-1]]
    assert np.max(abs(np.diff(g))) <= step/100+1e-10
    if step == 2:
        assert np.array_equal(g, trace(q, y)[1])
    return g


def audit(q, path):
    totals = np.zeros((2, 5), dtype=int)
    for key, y, native, ref, n in cases(q, path):
        fit(q, y, 2)
        g = fit(q, y, 4)
        x = y/g
        labels = nearest(q, x)
        side = nearest(q, split(x, q[labels], 8)[2])
        for row, out in zip(totals, [labels, side], strict=True):
            row += tally(out, native, ref, n)
        if key == (7120104, "90"):
            assert labels[226] == side[226] == 48 and ref[226] == native[226] == 49
        if key == (7150102, '74'):
            bound(q, y, ref)
            for j in (87, 88):
                print(j, g[j], ref[j], native[j], labels[j], side[j])
    print(path.name, totals.tolist())


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    for name in sys.argv[2:]:
        audit(points(Path(sys.argv[1])), Path(name))
