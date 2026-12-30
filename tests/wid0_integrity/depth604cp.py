# SPDX-License-Identifier: GPL-3.0-or-later
"""Necessary five-step coverage bounds before any score-based pruning."""
from parent604cn import np, Path, sys, BLOCKS
from local604cl import contributions


def eligible(pool, t, depth=5):
    return [i for i, w in enumerate(pool) if (int(w)^t).bit_count() <= 2*depth]


def report(d):
    for seed, blocks in BLOCKS.items():
        if seed == 30126424:
            continue
        for j in blocks:
            for arm in (0, 1):
                with np.load(d/f'cn-{seed}-{arm}-{j}.npz') as z:
                    pool, t = z['pool'], int(z['target'])
                ix = eligible(pool, t)
                print(seed, j, arm, 'eligible', len(ix), 'first', ix[0]+1,
                      'top 24', sum(i < 24 for i in ix))
                if seed == 29126417:
                    with np.load(d/f'cl-{seed}-{arm}-{j}.npz') as z:
                        np.testing.assert_array_equal(pool, z['ranked'])
                        score = contributions(pool, z['soft']).cumsum(1)[:, -1]
                    with np.load(d/f'cp-{arm}.npz') as z:
                        start = int(z['start'])
                    i = pool.tolist().index(start)
                    same = (pool >> 34) == (start >> 34)
                    print('nearest ranks native/soft overall and within start state',
                          i+1, 1+sum(score > score[i]), same[:i+1].sum(),
                          1+sum(score[same] > score[i]), 'group size', same.sum())


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    report(Path(sys.argv[1]).resolve())
