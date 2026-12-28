"""Blind smooth gain traceback and fixed neighbor cancellation. Offline only."""
from pathlib import Path
import sys
import json
import numpy as np
from check671 import collect
from hold715 import CASES, LABELS
from phase714 import split
from window714 import cases, points, nearest, tally, TARGETS


def trace(q, y):
    g = np.arange(50, 121)/100
    obs = np.min(abs(y[:, None, None]-g[:, None]*q)**2, axis=2)+.001*(g-1)**2
    k = np.arange(len(g))
    prev = k[:, None]+np.arange(-2, 3)
    cost = np.where((prev >= 0) & (prev < len(g)), 4*(.01*(prev-k[:, None]))**2, np.inf)
    prev = prev.clip(0, len(g)-1)
    best = obs[0]
    back = np.empty(obs.shape, dtype=int)
    for t in range(1, len(y)):
        step = best[prev]+cost
        back[t] = prev[k, step.argmin(axis=1)]
        best = obs[t]+step.min(axis=1)
    idx = np.empty(len(y), dtype=int)
    idx[-1] = best.argmin()
    for t in range(len(y)-1, 0, -1):
        idx[t-1] = back[t, idx[t]]
    gain = g[idx]
    assert np.max(abs(np.diff(idx))) <= 2
    x = y/gain
    score = sum(abs(y-gain*q[nearest(q, x)])**2+.001*(gain-1)**2)+4*sum(np.diff(gain)**2)
    assert abs(score-best.min()) < 1e-10 and score <= obs[:, 50].sum()+1e-10
    return x, gain


def check(q):
    # Independent exhaustive search over a short segment with both grid edges.
    grid = np.arange(50, 121)/100
    i, j, k = np.where(np.ones((71, 71, 71), dtype=bool))
    paths = grid[np.array([i, j, k]).T[(abs(i-j)<=2) & (abs(j-k)<=2)]]
    for g in (.5, .78, 1.2):
        y = g*q[[21, 42, 52]]+[.011j, -.009, .006]
        _, gain = trace(q, y)
        loss = np.min(abs(y[:, None]-paths[:, :, None]*q)**2, axis=2)
        cost = (loss+.001*(paths-1)**2).sum(axis=1)+4*(np.diff(paths)**2).sum(axis=1)
        assert np.array_equal(gain, paths[cost.argmin()])


def audit(q, path):
    total = np.zeros((3, 5), dtype=int)
    for key, y, native, ref, n in cases(q, path):
        x, gain = trace(q, y)
        labels = nearest(q, x)
        side = nearest(q, split(x, q[labels], 8)[2])
        out = [native, labels, side]
        for row, a in zip(total, out, strict=True):
            row += tally(a, native, ref, n)
        print(key, 'bits', *[tally(a, native, ref, n)[0] for a in out],
              'new', *[np.flatnonzero((a[:n] != ref[:n]) & (native[:n] == ref[:n])).tolist()
                       for a in out[1:]])
        for j in np.flatnonzero((labels[:n] != ref[:n]) | (side[:n] != ref[:n])):
            print("residual", key, j, gain[j], ref[j], native[j], labels[j], side[j])
        for j in TARGETS.get(key, ()):
            print(j, gain[j], ref[j], native[j], labels[j], side[j])
    print(path.name, total.tolist())


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    q = points(Path(sys.argv[1]))
    check(q)
    seen = set()
    for name in sys.argv[2:]:
        path = Path(name)
        lines = path.read_text().splitlines()
        rows = [json.loads(s) for s in lines]
        seeds = {r['seed'] for r in rows}
        assert len(seeds) == 4 and not seen.intersection(seeds) and len(rows) == 28
        seen.update(seeds)
        if seeds.intersection(s for _, s in CASES):
            events = collect(lines, CASES, LABELS)
            assert all(e['ok'] and e['clean'] and not e['sign_errors']
                       and not any(e['erased']) for e in events)
        audit(q, path)
