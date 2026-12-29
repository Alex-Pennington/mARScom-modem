"""Independently trace minimum-cost and truth-constrained gains. No receiver changes."""
import ast
from pathlib import Path
import sys
import numpy as np
from scipy.spatial import cKDTree
from rotate717 import ANGLES, ROT, G, PRIOR, cases, points, nearest, trace, tally, runs


def paths(q, tree, y, angles, truth=None):
    z = y[:, None]*ROT[angles]
    x = np.ascontiguousarray(z[:, :, None]/G)
    dist, labels = tree.query(x.view(float).reshape(x.shape+(2,)))
    cost = (dist*G)**2+PRIOR
    if truth is not None:
        cost[labels != truth[:, None, None]] = np.inf
    idx = np.arange(len(G))
    prev = idx[:, None]+np.arange(-2, 3)
    bad = (prev < 0) | (prev >= len(G))
    prev = prev.clip(0, len(G)-1)
    penalty = np.where(bad, np.inf, 4*(G[prev]-G[:, None])**2)
    best = cost[0]
    back = np.empty(cost.shape, dtype=np.uint8)
    for t in range(1, len(y)):
        v = best[:, prev]+penalty
        back[t] = prev[idx, v.argmin(axis=2)]
        best = cost[t]+v.min(axis=2)
    state = best.argmin(axis=1)
    score = best.min(axis=1)
    a = np.arange(len(angles))
    gains = np.empty(z.shape)
    for t in range(len(y)-1, -1, -1):
        gains[t] = G[state]
        if t:
            state = back[t, a, state]
    ok = np.isfinite(score)
    assert ok.any() and abs(np.diff(gains[:, ok], axis=0)).max() < .0200001
    out = nearest(q, (z/gains).ravel()).reshape(z.shape)
    if truth is not None:
        assert (out[:, ok] == truth[:, None]).all()
    loss = (abs(z-gains*q[out])**2+.001*(gains-1)**2).sum(axis=0)
    loss += 4*(np.diff(gains, axis=0)**2).sum(axis=0)
    assert abs(score[ok]-loss[ok]).max() < 1e-10
    return score, out


def vote(out):
    # At most one label can command a strict majority. Otherwise retain center.
    result = out[:, 10].copy()
    for col in out.T:
        yes = (out == col[:, None]).sum(axis=1) >= 11
        result[yes] = col[yes]
    return result


def audit(q, tree, path, recorded):
    total = np.zeros((2, 5), dtype=int)
    for key, y, native, ref, n in cases(q, path):
        angle, feasible = recorded.pop(key)
        i = angle+60
        assert 10 <= i <= 110
        x, _ = trace(q, y*ROT[i])
        blind = nearest(q, x)
        full = not np.array_equal(blind[:n], ref[:n])
        angles = np.arange(121) if full else np.arange(i-10, i+11)
        score, out = paths(q, tree, y, angles)
        j = score.argmin()
        assert angles[j] == i and np.array_equal(out[:, j], blind)
        voted = vote(out[:, j-10:j+11])
        if full:
            assert n == 256
            constrained, _ = paths(q, tree, y, angles, ref)
            assert runs(np.isfinite(constrained)) == feasible
            assert (constrained >= score-1e-10).all()
            k = constrained.argmin()
            exact = (out == ref[:, None]).all(axis=0)
            print(key, angle, 'exact', runs(exact), 'best exact', ANGLES[k],
                  'gap', round(constrained[k]-score[j], 8),
                  'same angle gap', round(constrained[k]-score[k], 8))
        if (blind != voted).any():
            print('change', key, np.flatnonzero(blind != voted))
        for row, a in zip(total, [blind, voted], strict=True):
            row += tally(a, native, ref, n)
    print(path.name, total.tolist())


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    q = points(Path(sys.argv[1]))
    tree = cKDTree(np.column_stack((q.real, q.imag)))
    recorded = {}
    for line in Path(sys.argv[2]).read_text().splitlines():
        if ' chosen ' in line:
            key, tail = line.split(' chosen ')
            angle, feasible = tail.split(' bits ')[0].split(' feasible ')
            recorded[ast.literal_eval(key)] = int(angle), ast.literal_eval(feasible)
    assert len(recorded) == 84
    for name in sys.argv[3:]:
        audit(q, tree, Path(name), recorded)
    assert not recorded
