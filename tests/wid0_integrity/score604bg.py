# SPDX-License-Identifier: GPL-3.0-or-later
"""Does the one newly available word actually win the frozen comparison?"""
from proposals604bg import Path, sys, np, data, blind, proposals, rivals, grade, solve


def report(folder):
    rows = list(data(folder))
    old = [blind(c, u) for _, _, c, u, _, _ in rows]
    fit = [rivals(c, pool, t)[0] for (_, _, c, _, _, t), pool in zip(rows[:3], old[:3])]
    _, w, _, hi = solve(np.vstack(fit))
    assert abs(hi+0.0895025413) < 1e-6
    for (seed, j, c, u, words, t), raw in zip(rows, old, strict=True):
        wide = [proposals(c, u, v, 24) for v in words[:2]]
        pool = np.unique(np.vstack([raw, *wide]), axis=0)
        errors = (pool != t).sum(1)
        diff, items = rivals(c, pool, t)
        n, margin = grade((diff, items), w)
        winner = items[int((diff@w).argmax())][1]
        distance = 0 if not n and not errors.min() and margin < 0 else int((winner != t).sum())
        assert abs(margin) > 1e-10
        print(seed, j, len(pool), errors.min(), n, margin, distance, flush=True)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    report(Path(sys.argv[1]))
