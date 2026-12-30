# SPDX-License-Identifier: GPL-3.0-or-later
"""Compare actual leading words when only the proposal mask changes."""
from controls604bj import archive, rescore, fitted, np, paths, Path, sys
from best604ap import union
from phase604bf import features


def report(d, source):
    _, w = fitted(source)
    for seed, j, level, c, a, b, t in archive(d):
        with np.load(d/f'{seed}-{level}-{j}-0.npz', allow_pickle=False) as z:
            u, labels = z['used'], z['labels']
        pools = [a, b]
        for mask in (u, union(u)):
            x, y = rescore(c, mask, labels).reshape(40, 2).T/2
            pools.append(paths(np.column_stack((x+y, x-y, y-x, -x-y)), width=24)[0])
        pools.append(np.unique(np.vstack(pools[2:]), axis=0))
        leaders = []
        for pool in pools:
            values = features(c, pool) @ w
            assert (abs(values - values.max()) < 1e-10).sum() == 1
            leaders.append(pool[values.argmax()])
        print(seed, j, level, [int((v != t).sum()) for v in leaders],
              [int((v != leaders[2]).sum()) for v in leaders],
              [bool((p == t).all(1).any()) for p in pools[2:]], flush=True)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    report(Path(sys.argv[1]), Path(sys.argv[2]))
