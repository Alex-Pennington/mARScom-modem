# SPDX-License-Identifier: GPL-3.0-or-later
"""Feasible weights for preserving two specific WID decisions, including ties."""
from contextlib import chdir
from tempfile import TemporaryDirectory

from dynamic604cg import replay, case, np, Path, sys, pack, explained


def feasible(before, after, target):
    """Union over target timings of intersections against all rival timings."""
    assert before.shape == after.shape and len(before) > 1
    assert np.isfinite(before).all() and np.isfinite(after).all()
    x, y = (np.delete(s, target, axis=0).ravel() for s in (before, after))
    for j, (a, b) in enumerate(zip(before[target], after[target])):
        left, right = a-x, b-y
        if np.any((left < 0) & (right < 0)):
            continue
        up, down = left < 0, right < 0
        lo = (-left[up]/(right[up]-left[up])).max(initial=0.)
        hi = (left[down]/(left[down]-right[down])).min(initial=1.)
        if lo <= hi:
            for alpha in (lo, hi):
                assert ((1-alpha)*left+alpha*right).min() >= -1e-12
            yield j, float(lo), float(hi)


def overlap(a, b):
    return [(max(l, u), min(h, v)) for _, l, h in a for _, u, v in b if max(l, u) <= min(h, v)]


def leaders(before, after, ids, truth, lo, hi):
    """Upper envelope of all timing lines over a closed weight range."""
    lines = sorted((float(b-a), float(a), i) for i, (a, b) in
                   enumerate(zip(before.ravel(), after.ravel())))
    hull = []
    for slope, base, i in lines:
        while hull:
            m, c, _, start = hull[-1]
            if m == slope:
                hull.pop()
                continue
            cross = (c-base)/(slope-m)
            if cross > start:
                break
            hull.pop()
        hull.append((slope, base, i, cross if hull else -np.inf))
    for k, (_, _, i, start) in enumerate(hull):
        end = hull[k+1][3] if k+1 < len(hull) else np.inf
        left, right = max(lo, start), min(hi, end)
        if left >= right:
            continue
        # Only claim strict winners in open segments. Check endpoints too
        # when a single line spans the full closed requested range.
        for alpha in (left, (left+right)/2, right):
            scores = ((1-alpha)*before+alpha*after).ravel()
            assert scores.max()-scores[i] < 1e-12
            if left == lo and right == hi:
                others = np.delete(scores.reshape(before.shape), i//before.shape[1], axis=0)
                assert scores[i]-others.max() > 1e-12
        yield left, right, (int(ids[i//before.shape[1]])^truth).bit_count()


def collect(d, seed, j, required=None):
    # Reuse the instrumented 604cf executable without assuming truth was reachable.
    with TemporaryDirectory() as tmp, chdir(tmp):
        obs, log = replay(d, d/'pooling604cf', case(seed))
        stats = np.fromfile('moments.bin', dtype=np.float64).reshape(-1, 26, 16)
    _, t, arms = obs
    assert arms[0] == arms[1] and arms[0][2] and arms[0][3] == 4*len(t)
    actual = pack(arms[0][-1], j)
    truth = pack(t, j)
    assert (truth^actual).bit_count() == (16 if j == 8 else 21)
    pos = [line.split()[2] for line in log if line.startswith('Trace 0 ')][j]
    e, = [line.split() for line in log if line.startswith(f'Energy604 0 {pos} ')]
    assert list(map(int, e[3:6])) == [-10, 96, 2496]
    energy = np.array(list(map(float.fromhex, e[6:]))).reshape(26, 3).sum(0)
    rows = [line.split() for line in log if line.startswith('Align604 ')]
    assert len(rows) == len(stats)
    indices = [i for i, row in enumerate(rows) if row[1:3] == ['0', pos]]
    assert len(indices) == 1537+8*820
    x = stats[indices]
    old = explained(x).sum(1)/energy
    np.testing.assert_allclose(old, [list(map(float.fromhex, rows[i][4:])) for i in indices],
                               atol=1e-12, rtol=0)
    new = (explained(x[:, [0, -1]]).sum(1)+explained(x[:, :-1]+x[:, 1:]).sum(1))/(2*energy)
    visits = [int(rows[i][3]) for i in indices]
    assert visits[int(old.max(1).argmax())] == actual
    target = truth if j == 8 else actual
    for n in (1537, len(indices)):
        ids, idx = np.unique(visits[:n], return_index=True)
        i, = np.flatnonzero(ids == target)
        bounds = list(feasible(old[idx], new[idx], i))
        print(seed, len(ids), bounds, flush=True)
        if required:
            for _, lo, hi in required:
                print('leaders', list(leaders(old[idx], new[idx], ids, truth, lo, hi)))
        yield bounds


def report(d):
    a = list(collect(d, 30126424, 8))
    b = list(collect(d, 29126417, 0, a[0]))
    for name, first, second in zip(('initial', 'visited'), a, b):
        print(name, 'shared', overlap(first, second))


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    report(Path(sys.argv[1]).resolve())
