# SPDX-License-Identifier: GPL-3.0-or-later
"""Evaluate the discovery-only optimum on controls without refitting."""
from phase604bf import Path, sys, np, data, transfer, block, solve, direct


def grade(rows, w):
    d, items = rows
    margins = d@w
    c, v, ref, scale = items[int(margins.argmax())]
    check = (direct(c, v)-ref)@w/scale
    assert abs(check-margins.max()) < 1e-10
    return int((margins > 0).sum()), float(check)


def freeze(source, archive):
    cases = data(source)
    fit = [block(c, u, t) for _, _, c, u, _, t in (next(cases) for _ in range(3))]
    _, w, _, hi = solve(np.vstack([d for d, _ in fit]))
    assert hi < 0 and abs(hi+0.0895025413) < 1e-6
    print('fit', hi, 'positive weights', np.flatnonzero(w), w[w > 0], flush=True)
    for s, j, c, u, _, t in cases:
        print(s, j, 'control', *grade(block(c, u, t), w), flush=True)
    for s, j, level, c, u, t in transfer(archive):
        print(s, j, level, *grade(block(c, u, t), w), flush=True)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    freeze(Path(sys.argv[1]), Path(sys.argv[2]))
