# SPDX-License-Identifier: GPL-3.0-or-later
"""Frozen start diversity check on cached lists and exact path scores."""
from bound604cq import BLOCKS, Path, sys, np, eligible, paths, expand


def spread(pool, n=64):
    words = list(dict.fromkeys(pool))
    if not 0 < n <= len(words):
        raise ValueError('insufficient distinct starts or invalid budget')
    nearest = [41]*len(words)
    chosen = []
    for _ in range(n):
        w = words[nearest.index(max(nearest))]
        chosen.append(w)
        nearest = [min(d, (w^v).bit_count()) for v, d in zip(words, nearest)]
    return chosen


def compare(d, seed, j, arm):
    with np.load(d/f'cn-{seed}-{arm}-{j}.npz') as z:
        pool = z['pool'].tolist()
        chosen = spread(pool)
        t = int(z['target'])
    with np.load(d/f'cq-{seed}-query-{arm}-{j}.npz') as z:
        assert t == int(z['target'])
        q = dict(zip(z['ids'].tolist(), z['scores'].tolist(), strict=True))
        candidates = [pool[i] for i in eligible(pool, t)]
        assert z['starts'].tolist() == candidates
    feasible = set()
    for w in candidates:
        if (w^t).bit_count() < 7:
            assert (seed, j) == (29126415, 0) and max(q[v] for v in expand([w])) <= q[w]
        elif paths(w, t, q)[0] is not None:
            feasible.add(w)
    def stats(selection):
        return (min((w^t).bit_count() for w in selection),
                len(set(selection).intersection(candidates)), len(feasible.intersection(selection)))
    print(seed, j, arm, 'possible', len(feasible), 'native', stats(pool[:64]),
          'spread', stats(chosen), flush=True)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    original, fresh = map(Path, sys.argv[1:])
    for seed, blocks in BLOCKS.items():
        if seed != 30126424:
            for j in blocks:
                for arm in (0, 1):
                    compare(original, seed, j, arm)
    for arm in (0, 1):
        compare(fresh, 32126442, 1, arm)
