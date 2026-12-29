"""Frozen 725 fit on shifted waveforms. Use truth only for scoring and bounds."""
from collections import Counter, defaultdict
import json
from pathlib import Path
import sys

import numpy as np
from scipy.optimize import linprog

from lower725 import nearest, options, points, records, tally
from shift727 import CASES, LABELS


def feasible(q, label, anchor, directions, bounds):
    # Maximize minimum squared-distance advantage over every rival, capped
    # at one. x = anchor + sum(coef * direction). Fail on ambiguous ties.
    r = q[label]
    rivals = np.delete(q, label)
    base = abs(anchor-rivals)**2 - abs(anchor-r)**2
    columns = [2*(d*(rivals-r).conjugate()).real for d in directions]
    fit = linprog([0]*len(columns)+[-1], A_ub=np.column_stack(columns+[np.ones(len(base))]),
                  b_ub=base, bounds=[*bounds, (None, 1)], method='highs',
                  options={'primal_feasibility_tolerance': 1e-9,
                           'dual_feasibility_tolerance': 1e-9})
    assert fit.success, fit.message
    v = anchor + sum(d*w for d, w in zip(directions, fit.x[:-1], strict=True))
    margin = min(abs(v-rivals)**2) - abs(v-r)**2
    assert abs(min(1, margin)-fit.x[-1]) < 1e-7 and abs(margin) > 1e-7
    assert (nearest(q, np.array([v]))[0] == label) == (margin > 0)
    return margin > 0


def limits(q, label, a, b):
    # Independent, per-symbol oracle with no smoothness or receiver constraints.
    blend = feasible(q, label, a, [b-a], [(0, 1)])
    scale = feasible(q, label, 0j, [(a+2*b)/3], [(0, None)])
    both = feasible(q, label, 0j, [a, b], [(0, None)]*2)
    assert both or not (blend or scale)
    return int(blend), int(scale), int(both)


def check():
    # A symbol reachable by blending alone, scaling alone, both together,
    # or neither. Include a target reachable by either operation.
    q = np.array([1+0j, 1+.2j, 1-.2j, .8+0j, 1.2+0j])
    assert limits(q, 0, 1+1j, 1-1j) == (1, 0, 1)
    assert limits(q, 0, 2+0j, 2+0j) == (0, 1, 1)
    assert limits(q, 0, 2+2j, 2-2j) == (0, 0, 1)
    assert limits(q, 0, 1j, 2j) == (0, 0, 0)
    assert limits(q, 0, 1+0j, 1+0j) == (1, 1, 1)


def common_path(q, y, z, ref, n):
    """Require one common gain for both raw branches including correct neighbors."""
    grid = np.arange(25, 121)/100
    a, b = y[:n], z[:n]
    raw = nearest(q, a)
    agree = raw == nearest(q, b)
    v = (a+2*b)/3
    labels = nearest(q, (v[:, None]/grid).ravel()).reshape(n, -1)
    labels = np.where(agree[:, None] & (grid >= .90), raw[:, None], labels)
    ok = labels == ref[:n, None]
    if not ok.any(axis=1).all():
        return None
    # Minimize the largest single step, retaining only exact labels.
    distance = abs(np.arange(len(grid))[:, None]-np.arange(len(grid)))
    cost = np.where(ok[0], 0, len(grid))
    back = []
    for allowed in ok[1:]:
        edge = np.maximum(cost, distance)
        back.append(edge.argmin(axis=1))
        cost = np.where(allowed, edge.min(axis=1), len(grid))
    k = [cost.argmin()]
    for pred in reversed(back):
        k.append(pred[k[-1]])
    gain = grid[k[::-1]]
    assert abs(abs(np.diff(gain)).max()-cost.min()/100) < 1e-9
    restored = np.where(agree & (gain >= .90), raw, nearest(q, (a/gain+2*b/gain)/3))
    assert np.array_equal(restored, ref[:n])
    return int(cost.min())


def audit(q, path):
    rows = [json.loads(line) for line in path.read_text().splitlines()]
    totals = defaultdict(Counter)
    for row, (key, y, z, native, ref, n) in zip(rows, records(q, path, CASES, LABELS),
                                              strict=True):
        label = key[1]
        stats = totals[label]
        # Freeze both branches and the near-unity exception before using truth.
        _, out, g, h = options(q, y, z, 25)
        errors, corrected, lost, introduced, tail = tally(out, native, ref, n)
        old = row['whole']['errors']
        bad = np.flatnonzero(out[:n] != ref[:n])
        touched = (g == .25) | (h == .25)
        stats.update(rows=1, native_bits=old, native_wrong=int(old > 0),
                     native_clean_wrong=int(old > 0 and row['whole']['clean']),
                     restored=int(corrected), residual_bits=errors, wrong=int(errors > 0),
                     lost=int(lost), introduced=int(introduced), tail=int(tail),
                     bad_symbols=len(bad), at_limit=int(touched[bad].sum()),
                     flagged=int(touched.any()), unflagged_wrong=int(errors > 0 and not touched.any()))
        if len(bad):
            step = common_path(q, y, z, ref, n)
            print('common gain required step in hundredths', *key, step)
        for j in bad:
            a, b = y[j]/g[j], z[j]/h[j]
            mix, scale, both = limits(q, ref[j], a, b)
            stats.update(blend=mix, scale=scale, combined=both, impossible=1-both)
            print(*key, j, g[j], h[j], mix, scale, both)
    for label in LABELS:
        stats = totals[label]
        assert stats['native_wrong'] - stats['restored'] + stats['lost'] == stats['wrong']
        print(label, dict(stats))


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    check()
    audit(points(Path(sys.argv[1])), Path(sys.argv[2]))
