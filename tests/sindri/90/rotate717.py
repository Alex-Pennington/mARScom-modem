"""Common phase and smooth gain on retained first blocks. Angles in tenths of degrees."""
from pathlib import Path
import sys
import numpy as np
from scipy.spatial import cKDTree
from omit716 import G, PRIOR, cases, points, nearest, tally, trace

ANGLES = np.arange(-60, 61)
ROT = np.exp(-1j*np.deg2rad(ANGLES/10))
TARGET = {(7130103, '65'): [126], (7150102, '74'): [87, 88]}


def search(tree, y):
    # Time, angle, gain. Query the exact nearest neighbor on the normalized grid.
    x = np.ascontiguousarray(y[:, None, None]*ROT[:, None]/G)
    dist, label = tree.query(x.view(float).reshape(x.shape+(2,)))
    cost = (dist*G)**2+PRIOR
    best = cost[0]
    for row in cost[1:]:
        v = best.copy()
        for k in (1, 2):
            penalty = 4*(.01*k)**2
            np.minimum(v[:, k:], best[:, :-k]+penalty, out=v[:, k:])
            np.minimum(v[:, :-k], best[:, k:]+penalty, out=v[:, :-k])
        best = row+v
    return best.min(axis=1), label


def reachable(label, truth):
    # Truth only used after blind selection. Any gain path with the correct labels.
    states = label[0] == truth[0]
    for row, target in zip(label[1:], truth[1:], strict=True):
        v = states.copy()
        for k in (1, 2):
            v[:, k:] |= states[:, :-k]
            v[:, :-k] |= states[:, k:]
        states = v & (row == target)
    return states.any(axis=1)


def runs(mask):
    ix = ANGLES[mask]
    return [(int(a[0]), int(a[-1])) for a in np.split(ix, np.where(np.diff(ix)>1)[0]+1) if len(a)]


def audit(q, path):
    tree = cKDTree(np.column_stack((q.real, q.imag)))
    totals = np.zeros((2, 5), dtype=int)
    impossible = np.zeros(3, dtype=int)
    for key, y, native, ref, n in cases(q, path):
        score, label = search(tree, y)
        i = score.argmin()
        predictions = []
        for row, j in zip(totals, [60, i], strict=True):
            x, g = trace(q, y*ROT[j])
            out = nearest(q, x)
            loss = sum(abs(y*ROT[j]-g*q[out])**2+.001*(g-1)**2)+4*sum(np.diff(g)**2)
            assert abs(loss-score[j]) < 1e-10
            assert np.array_equal(out, label[np.arange(len(y)), j, np.rint(g*100).astype(int)-50])
            row += tally(out, native, ref, n)
            predictions.append(out)
        feasible = reachable(label[:n], ref[:n])
        impossible += [not feasible[60], not feasible.any(), not feasible[i]]
        print(key, 'chosen', ANGLES[i], 'feasible', runs(feasible),
              'bits', *[tally(a, native, ref, n)[0] for a in predictions])
        if key in TARGET:
            ix = TARGET[key]
            print('local', key, runs(reachable(label[ix], ref[ix])), 'target', ref[ix],
                  'native', native[ix], 'selected', predictions[1][ix])
        for j in np.flatnonzero((predictions[0] != predictions[1]) |
                                ((predictions[1] != ref) & (np.arange(len(y)) < n))):
            print('detail', key, j, ref[j], native[j], predictions[0][j], predictions[1][j])
    print(path.name, totals.tolist(), impossible.tolist())


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    for name in sys.argv[2:]:
        audit(points(Path(sys.argv[1])), Path(name))
