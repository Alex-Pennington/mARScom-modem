# SPDX-License-Identifier: GPL-3.0-or-later
"""Omit one lag without regenerating lists, refitting or normalizing again."""
from proposals604bg import Path, sys, np, data, blind, proposals, rivals, solve, digits


def terms(c, words, w):
    n = c.shape[1]
    z = c[np.arange(40), :, digits(words)]
    parts = [np.sum(np.abs(z)**2, axis=1)@w[:n]]
    for k in range(1, 9):
        p = (z[:, k:]*z[:, :-k].conj()).real.sum(axis=1)
        parts.append((9-k)*(p@w[n:])/36)
    return np.column_stack(parts)


def check(c, u, teachers, raw, t, w, detail):
    a, b = [proposals(c, u, v, 24) for v in teachers]
    pool = np.unique(np.vstack((raw, a, b)), axis=0)
    truth, = np.flatnonzero((pool == t).all(1))
    d, items = rivals(c, pool, t)
    wrong = np.delete(pool, truth, axis=0)
    parts = terms(c, pool, w)
    diff = np.delete(parts-parts[truth], truth, axis=0)/items[0][-1]
    total = diff.sum(1)
    np.testing.assert_allclose(total, d@w, atol=1e-12, rtol=1e-10)
    if detail:
        for i in np.argsort(-total)[:int((total > 0).sum())]:
            word = wrong[i]
            origins = [np.flatnonzero((x == word).all(1)).tolist() for x in (raw, a, b)]
            print('rival', origins, int((word != t).sum()), total[i], diff[i].round(8).tolist())
    for k in range(9):
        delta = total-diff[:, k] if k else total
        assert np.abs(delta).min() > 1e-10
        print(k, int((delta > 0).sum()), round(float(delta.max()), 8), flush=True)


def report(folder):
    rows = list(data(folder))
    base = {s: blind(c, u) for s, _, c, u, _, _ in rows if s != 4803156}
    fit = [rivals(c, base[s], t)[0] for s, _, c, _, _, t in rows[:3]]
    _, w, _, hi = solve(np.vstack(fit))
    assert abs(hi+0.0895025413) < 1e-6
    for s, j, c, u, words, t in rows:
        if s in (4802302, 4904881, 4906350):
            print(s, j)
            check(c, u, words[:2], base[s], t, w, s == 4802302)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    report(Path(sys.argv[1]))
