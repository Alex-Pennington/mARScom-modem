# SPDX-License-Identifier: GPL-3.0-or-later
"""Check the paired corrections with a second all-state computation."""
from sparse604bu import combinations, Path, sys, np, RANKS, read, scores, best
from drop604bu import winners


def report(d):
    for seed, j in RANKS:
        c, u, t, first, ref = read(d, seed, -3, j)
        wrong = np.flatnonzero(first != ref)
        for n in (1, 2):
            idx = np.array(list(combinations(wrong, n)))
            teachers = np.tile(first, (len(idx), 1))
            teachers[np.arange(len(idx))[:, None], idx] = ref[idx]
            soft = scores(c, u, teachers)
            wins = winners(t, soft)
            print(seed, j, n, int(wins.sum()), idx[wins].tolist(), flush=True)
        if (seed, j) == (29126416, 2):
            for arm in (0, 1):
                c, u, t, first, ref = read(d, seed, -3, j, arm)
                drop = scores(c, u, np.tile(first, (40, 1)), np.arange(40))
                win = np.flatnonzero(winners(t, drop))
                for k in win:
                    np.testing.assert_array_equal(best(drop[k]), t)
                print('arm', arm, 'drops', win.tolist(),
                      'originally wrong', (first[win] != ref[win]).tolist())


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    report(Path(sys.argv[1]))
