# SPDX-License-Identifier: GPL-3.0-or-later
"""Count guaranteed stronger original words at all three native offsets."""
from bound604cq import BLOCKS, Path, sys, np, eligible, expand, paths


def stronger(scores, i):
    assert np.isfinite(scores).all() and scores.shape[1] == 3
    return int(np.all(scores > scores[i]+1e-10, axis=1).sum())


def report(d):
    for a in (0, 1):
        total, count, bounds = 0, 0, []
        for seed, blocks in BLOCKS.items():
            if seed == 30126424:
                continue
            for j in blocks:
                with np.load(d/f'cn-{seed}-{a}-{j}.npz') as z:
                    pool, t = z['pool'].tolist(), int(z['target'])
                    native = dict(zip(z['ids'].tolist(), z['scores']))
                assert len(pool) == 1537 and len(set(pool)) >= 1536
                assert len(set(pool[i] for i in eligible(pool,t))) == len(eligible(pool,t))
                distinct = np.unique(pool, return_index=True)[1]
                with np.load(d/f'cq-{seed}-query-{a}-{j}.npz') as z:
                    q = dict(zip(z['ids'].tolist(), z['scores'].tolist()))
                    assert t == int(z['target'])
                    assert [i+1 for i in eligible(pool, t)] == z['ranks'].tolist()
                s = np.array([native[w] for w in pool])
                for i in eligible(pool, t):
                    total += 1
                    w = pool[i]
                    if (w^t).bit_count() < 7:
                        assert max(q[v] for v in expand([w])) <= q[w]
                        continue
                    steps, direct = paths(w, t, q)
                    if not steps:
                        continue
                    count += 1
                    k = stronger(s[distinct], int(np.flatnonzero(pool[i] == np.asarray(pool)[distinct])[0]))
                    bounds.append(k+1)
                    print(a, seed, j, i+1, steps, direct, k)
        print(a, 'reachable', count, 'eligible', total, 'best possible rank at least', min(bounds))


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    report(Path(sys.argv[1]).resolve())
