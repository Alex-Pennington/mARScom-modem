# SPDX-License-Identifier: GPL-3.0-or-later
"""Check if a wrong winner survives agreement of the two complete lists."""
from proposals604bg import Path, sys, np, data, blind, proposals, rivals, solve, features


def compare(c, t, w, raw, a, b):
    pool, ix = np.unique(np.vstack((raw, a, b)), axis=0, return_inverse=True)
    ix = ix.ravel()
    r, f, g = np.zeros((3, len(pool)), bool)
    r[ix[:len(raw)]] = True
    f[ix[len(raw):-len(b)]] = True
    g[ix[-len(b):]] = True
    assert (r.sum(), f.sum(), g.sum()) == (len(raw), len(a), len(b))
    shared = f & g
    q = features(c, pool)@w

    def winner(mask):
        ids = np.flatnonzero(mask)
        if not len(ids):
            return set()
        best = q[ids].max()
        return set(ids[np.isclose(q[ids], best, rtol=1e-12, atol=1e-12)])

    leaders = [winner(m) for m in (r, f & ~g, g & ~f, shared, f, g, r | f | g)]
    errors = (pool != t).sum(1)
    return (int(shared.sum()), int((shared & r).sum()),
            [int((errors[m] == 0).sum()) for m in (r, f, g, shared)],
            [sorted(int(errors[k]) for k in group) for group in leaders],
            len(leaders[4]) == 1 and leaders[4] == leaders[5],
            sum(bool(shared[k]) for k in leaders[-1]),
            sum(bool(r[k]) for k in leaders[3]))


def report(folder):
    rows = list(data(folder))
    pools = [blind(c, u) for _, _, c, u, _, _ in rows]
    fit = [rivals(c, p, t)[0] for (_, _, c, _, _, t), p in zip(rows[:3], pools[:3])]
    _, w, _, hi = solve(np.vstack(fit))
    assert abs(hi+0.0895025413) < 1e-6
    for (seed, j, c, u, words, t), p in zip(rows, pools, strict=True):
        a, b = [proposals(c, u, v, 24) for v in words[:2]]
        print(seed, j, *compare(c, t, w, p, a, b), flush=True)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    report(Path(sys.argv[1]))
