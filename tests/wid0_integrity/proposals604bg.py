# SPDX-License-Identifier: GPL-3.0-or-later
"""Separate availability of phase proposals from the ability to score truth."""
from phase604bf import np, sys, Path, data, blind, features, direct, bound, solve
from freeze604bf import grade
from best604ap import rescore, digits, paths, best


def proposals(c, u, teacher, width=2):
    center = np.zeros_like(u)
    center[:, u.shape[1]//2] = True
    soft = rescore(c, center, digits(teacher[None])[0])
    a, b = soft.reshape(40, 2).T/2
    pool, _, scores = paths(np.column_stack((a+b, a-b, b-a, -a-b)), width=width)
    assert pool.shape == (64*width, 40)
    np.testing.assert_array_equal(pool[scores.argmax()], best(soft))
    return pool


def rivals(c, pool, t):
    wrong = pool[(pool != t).any(1)]
    ref = direct(c, t)
    scale = ref[:c.shape[1]].mean()
    return (features(c, wrong)-ref)/scale, [(c, v, ref, scale) for v in wrong]


def report(folder):
    base, expanded = [], []
    stats = []
    for seed, j, c, u, words, t in data(folder):
        raw = blind(c, u)
        first, refined = [proposals(c, u, w) for w in words[:2]]
        extra = np.unique(np.vstack((first, refined)), axis=0)
        total = np.unique(np.vstack((raw, extra)), axis=0)
        base.append(rivals(c, raw, t))
        expanded.append(rivals(c, total, t))
        stats.append((seed, j, len(total)-len(raw),
                      *[int((pool != t).sum(1).min()) for pool in (first, refined, total)]))
    _, w, _, hi = solve(np.vstack([d for d, _ in base[:3]]))
    assert abs(hi+0.0895025413) < 1e-6
    for row, old, new in zip(stats, base, expanded, strict=True):
        before, _ = grade(old, w)
        after, margin = grade(new, w)
        assert before <= after
        print(*row, before, after, margin)
    for g in (expanded[:3], expanded[3:], expanded):
        print('common', *bound(g))


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    report(Path(sys.argv[1]))
