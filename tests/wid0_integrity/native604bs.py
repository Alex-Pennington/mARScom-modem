# SPDX-License-Identifier: GPL-3.0-or-later
"""Grade native lists on 604ao, keeping truth outside the selection path."""
from rival604br import Path, sys, np, fitted, paths, features, rank, soft_metric
from controls604bj import RANKS, rescore, best
from phase604bf import direct


def report(d, source):
    _, w = fitted(source)
    assert len(RANKS) == 5
    for seed, j in RANKS:
        for level in (-3, 8):
            with np.load(d/f'{seed}-{level}-{j}-0.npz', allow_pickle=False) as z:
                c, t = z['corr'], z['bits']
                soft = rescore(c, z['used'], z['labels'])
                np.testing.assert_array_equal(soft, z['scores'])
            if level < 0:
                low = t.copy()
            else:
                np.testing.assert_array_equal(low, t)
            x, y = soft.reshape(40, 2).T/2
            pool, _, q = paths(np.column_stack((x+y, x-y, y-x, -x-y)), width=24)
            assert len(pool) == 1536
            np.testing.assert_allclose(q, soft_metric(pool, soft), atol=1e-10)
            np.testing.assert_array_equal(pool[q.argmax()], best(soft))
            s = features(c, pool) @ w
            assert (abs(s - s.max()) < 1e-10).sum() == 1
            v = pool[s.argmax()]
            ref = direct(c, t)
            margin = (direct(c, v) - ref) @ w / ref[:15].mean()
            np.testing.assert_allclose(direct(c, v) @ w, s.max(), atol=1e-10)
            hit = np.flatnonzero((pool == t).all(1))
            ranks = [rank(a, hit.item()) for a in (q, s)] if hit.size else None
            print(seed, j, level, ranks, int((pool[q.argmax()] != t).sum()),
                  int((v != t).sum()), round(float(margin), 8), flush=True)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    report(Path(sys.argv[1]), Path(sys.argv[2]))
