# SPDX-License-Identifier: GPL-3.0-or-later
"""Paired identity, actual visit intersections and counterfactual abstention."""
from prune604db import Path, sys, np, improve, expand, rank
from novel604cy import original, RANKS


def agree(incumbents, after):
    if after[0] == after[1] and all(w != after[0] for w in incumbents):
        return after
    return incumbents


def search(q, old, starts):
    visited = old.union(starts)
    parents = starts[:32]
    for _ in range(2):
        visited.update(expand(parents))
        children, _ = improve(parents, q)
        parents = children[:8]
    return visited, rank(visited, q)[0]


def audit(native, extra, seed, j, a):
    with np.load(native/f'cn-{seed}-{a}-{j}.npz') as z:
        old, w, t = original(z), int(z['winner']), int(z['target'])
    discovery = seed == 29126417
    path = f'db-{a}-2' if discovery else f'dc-{seed}-{j}-{a}'
    with np.load(extra/(path+'.npz')) as z:
        q = dict(zip(z['ids'].tolist(), z['scores'].tolist(), strict=True))
        if discovery:
            with np.load(extra/f'cz-{seed}-{j}-{a}.npz') as cz:
                starts = cz['ordered'].tolist()
            expected = t
        else:
            assert t == int(z['target']) and w == int(z['winner'])
            starts, expected = z['starts'].tolist(), int(z['after'])
    assert rank(old, q)[0] == w and rank(starts, q) == starts and len(starts) == 64
    visited, v = search(q, old, starts)
    assert v == expected and all(np.isfinite(q[x]) for x in visited)
    return t, w, v, set(starts), visited, q


def report(native, extra):
    for seed, j in [*RANKS, (30126424, 3), (30126424, 4), (30126424, 8)]:
        t, w, v, starts, seen, q = zip(*(audit(native, extra, seed, j, a) for a in (0, 1)))
        assert t[0] == t[1] and w[0] == w[1]
        kept = agree(w, v)
        common = seen[0] & seen[1]
        diff = max(abs(q[0][x]-q[1][x]) for x in common)
        print(seed, j, 'shared starts', len(starts[0] & starts[1]),
              'visits', len(common), len(seen[0]), len(seen[1]), 'max difference', diff,
              'cross', v[0] in seen[1], v[1] in seen[0],
              'changed', v[0] != w[0], v[1] != w[1], 'same', v[0] == v[1],
              'retained errors', [(x^t[0]).bit_count() for x in kept], flush=True)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    report(*map(Path, sys.argv[1:]))
