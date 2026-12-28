"""Leave one observation out of a two-sided gain estimate. Offline I23."""
from pathlib import Path
import sys
import numpy as np
from path715 import cases, trace, split, tally, points, nearest
from ray713 import intervals


G = np.arange(50, 121)/100
PRIOR = .001*(G-1)**2
I = np.arange(len(G))
COST = np.where(abs(I[:, None]-I) <= 2, 4*(G[:, None]-G)**2, np.inf)


def incoming(cost):
    out = np.zeros_like(cost)
    for j in range(1, len(cost)):
        out[j] = (out[j-1]+cost[j-1]+COST).min(axis=1)
    return out


def omit(q, y):
    obs = np.min(abs(y[:, None, None]-G[:, None]*q)**2, axis=2)
    cost = obs+PRIOR
    score = incoming(cost)+PRIOR+incoming(cost[::-1])[::-1]
    full = (score+obs).min(axis=1)
    assert np.ptp(full) < 1e-10
    # Resolve numerical ties toward lower gain.
    gain = G[(score <= score.min(axis=1, keepdims=True)+1e-12).argmax(axis=1)]
    for j in (0, 87, 99, 226, 255):
        reduced = cost.copy()
        reduced[j] = PRIOR
        opt = (incoming(reduced)[-1]+reduced[-1]).min()
        assert abs(opt-score[j].min()) < 1e-10
    return gain


def feasible(q, y, ref, n):
    # Evaluation only. Constrain payload positions, leaving the short tail free.
    lo, hi = intervals(q, y[:n], ref[:n])
    ok = (1/G > lo[:, None]) & (1/G < hi[:, None])
    assert np.array_equal(ok, np.array([nearest(q, y[:n]/g) == ref[:n] for g in G]).T)
    can = ok[0]
    for row in ok[1:]:
        can = row & (np.convolve(can.astype(int), np.ones(5), 'same') > 0)
    return [int(not can.any()), int((hi <= lo).sum()), int((~ok.any(axis=1)).sum())]


def audit(q, path):
    totals = np.zeros((2, 5), dtype=int)
    stats = np.zeros(3, dtype=int)
    for key, y, native, ref, n in cases(q, path):
        gain = omit(q, y)
        x = y/gain
        labels = nearest(q, x)
        side = nearest(q, split(x, q[labels], 8)[2])
        earlier, old_gain = trace(q, y)
        old = nearest(q, split(earlier, q[nearest(q, earlier)], 8)[2])
        counts = feasible(q, y, ref, n)
        stats += counts
        if counts[0]:
            print('infeasible', key, counts)
        for row, out in zip(totals, [labels, side], strict=True):
            row += tally(out, native, ref, n)
        for j in np.flatnonzero((old[:n] != ref[:n]) | (side[:n] != ref[:n])):
            print(key, j, old_gain[j], gain[j], ref[j], native[j], old[j], labels[j], side[j])
    print(path.name, totals.tolist(), stats.tolist())


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    for name in sys.argv[2:]:
        audit(points(Path(sys.argv[1])), Path(name))
