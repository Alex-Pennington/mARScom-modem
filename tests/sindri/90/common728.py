"""Test common gain fits on saved observations. Truth is restricted to scoring."""
from collections import defaultdict
from pathlib import Path
import sys

import numpy as np

from lower725 import gain_path, nearest, options, panel, points, records, tally
from shift727 import CASES, LABELS

GRID = np.arange(25, 121)/100
JUMP = np.abs(np.arange(len(GRID))[:, None]-np.arange(len(GRID)))
COST = np.where(JUMP <= 2, 4*(JUMP/100)**2, np.inf)


def best_path(data, allowed):
    obs = np.where(allowed, data+.001*(GRID-1)**2, np.inf)
    best = obs[0]
    back = []
    for row in obs[1:]:
        choices = best+COST
        back.append(choices.argmin(axis=1))
        best = row+choices.min(axis=1)
    if not np.isfinite(best.min()):
        return None, None
    path = [best.argmin()]
    for pred in reversed(back):
        path.append(pred[path[-1]])
    idx = (np.arange(len(data)), np.array(path[::-1]))
    g = GRID[idx[1]]
    parts = np.array([data[idx].sum(), .001*((g-1)**2).sum(), 4*(np.diff(g)**2).sum()])
    assert allowed[idx].all() and abs(parts.sum()-best.min()) < 1e-10
    return idx, parts


def common(q, y, z, weight):
    # For a common symbol, minimizing two weighted squared errors is equivalent
    # to fitting the weighted mean. The discarded variance is independent of gain.
    mean = (1-weight)*y+weight*z
    symbols = GRID[:, None]*q
    loss = (1-weight)*abs(y[:, None, None]-symbols)**2 + weight*abs(z[:, None, None]-symbols)**2
    constant = weight*(1-weight)*abs(y-z)**2
    data = loss.min(axis=2)-constant[:, None]
    assert abs(data - (abs(mean[:, None, None]-symbols)**2).min(axis=2)).max() < 1e-10
    idx, parts = best_path(data, np.ones_like(data, dtype=bool))
    assert np.array_equal(GRID[idx[1]], gain_path(q, mean, 25)[1])
    # Fixed two-thirds slicing for both fits. The input weight only affects gain.
    v = (y+2*z)/3
    labels = nearest(q, (v[:, None]/GRID).ravel()).reshape(len(y), -1)
    raw = nearest(q, y)
    keep = (raw == nearest(q, z))[:, None] & (GRID >= .90)
    labels = np.where(keep, raw[:, None], labels)
    return labels[idx], data, labels, parts


def captures(q, paths):
    yield from panel(q, paths[:-1])
    yield from records(q, paths[-1], CASES, LABELS)


def audit(q, paths):
    stats = defaultdict(lambda: np.zeros((3, 9), dtype=int))
    seen = set()
    gaps = defaultdict(list)
    for key, y, z, native, ref, n in captures(q, paths):
        assert key not in seen
        seen.add(key)
        cohort = key[0]//10000
        group = 'zero' if key[1] == '00' else str(cohort) if cohort >= 724 else 'prior'
        base = options(q, y, z, 25)[1]
        fits = [common(q, y, z, weight) for weight in (2/3, .5)]
        for i, out in enumerate([base]+[fit[0] for fit in fits]):
            scores = tally(out, native, ref, n)
            lost = np.any(out[:n] != ref[:n]) and np.all(base[:n] == ref[:n])
            stats[group][i] += [1, int(scores[0] > 0), *scores, int(lost),
                                int(((out[:n] != ref[:n]) & (base[:n] == ref[:n])).sum())]
            if i and scores[0] and group != 'zero':
                # Diagnostic only. Restrict the identical objective to gain
                # sequences giving correct output decisions throughout the block.
                _, data, labels, parts = fits[i-1]
                allowed = np.ones_like(data, dtype=bool)
                allowed[:n] = labels[:n] == ref[:n, None]
                idx, exact = best_path(data, allowed)
                assert idx is not None and np.array_equal(labels[idx][:n], ref[:n])
                delta = exact-parts
                assert delta.sum() >= -1e-10
                gaps[i].append(delta)
                print(*key, i, scores[0], 'exact minus blind', delta, delta.sum())
    for group, rows in stats.items():
        print(group, rows.tolist())
    for i, rows in gaps.items():
        d = np.array(rows)
        print('fit', i, len(d), 'positive components', (d > 1e-10).sum(axis=0),
              'mean components', d.mean(axis=0), 'total gap range', d.sum(axis=1).min(),
              d.sum(axis=1).max())


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    audit(points(Path(sys.argv[1])), list(map(Path, sys.argv[2:])))
