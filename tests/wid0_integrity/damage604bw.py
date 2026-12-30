# SPDX-License-Identifier: GPL-3.0-or-later
"""Freeze direct digit selection and audit bit changes relative to final stock."""
from digit604bv import Path, sys, np, digits, coherent, project, rescore, paths
from pool604bt import cases, choose
from source604ax import TARGETS, trained


def damage(stock, candidate, t):
    before = stock != t
    after = candidate != t
    return tuple(int(x.sum()) for x in (before, after, before & ~after,
                                         ~before & after, before & after))


def select(c, u, labels):
    m = coherent(c, u, labels)
    np.testing.assert_allclose(project(m), rescore(c, u, labels), atol=1e-10)
    pool, d, q = paths(m, width=24)
    digit = m[np.arange(40), d].sum(1)
    i = choose(digit, np.ones(len(pool), dtype=bool))
    return pool[i], pool[q.argmax()]


def report(folder, fresh):
    for seed, j in TARGETS.items():
        with np.load(folder/f'{seed}.npz', allow_pickle=False) as z:
            c, u, words, t = [z[k] for k in ('corr', 'used', 'words', 'target')]
        first, refined, _, _, stock = words
        v, bit = select(c, u, digits(first[None])[0])
        np.testing.assert_array_equal(bit, refined)
        np.testing.assert_array_equal(bit, trained(c, u, first))
        print(seed, j, *damage(stock, v, t), 'teacher distances',
              int((v != first).sum()), int((v != refined).sum()), flush=True)
    for key, c, u, labels, t in cases(fresh):
        v, bit = select(c, u, labels)
        np.testing.assert_array_equal(bit, t)
        print(*key, *damage(t, v, t), flush=True)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    report(Path(sys.argv[1]), Path(sys.argv[2]))
