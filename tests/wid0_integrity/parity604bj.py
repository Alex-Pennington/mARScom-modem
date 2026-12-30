# SPDX-License-Identifier: GPL-3.0-or-later
"""Compare shared and disjoint scores without changing proposals or lags."""
from split604bj import np, Path, sys, cases, masked, features, grade
from controls604bj import archive
from lags604bh import terms


def leaders(c, w, pool, keep):
    a, b = [features(masked(c, mask), pool)@w for mask in (keep, ~keep)]
    return a, b, a+b


def choose(words, q):
    ix = np.flatnonzero(np.isclose(q, q.max(), rtol=1e-12, atol=1e-12))
    return words[ix[0]] if len(ix) == 1 else None


def ablate(c, w, a, b, t):
    keep = np.arange(40) % 2 == 0
    def pick(pool):
        scores = leaders(c, w, pool, keep)
        # No odd lag can connect indices of the same parity.
        np.testing.assert_allclose(scores[-1], terms(c, pool, w)[:, ::2].sum(1),
                                   rtol=1e-11, atol=1e-10)
        return [choose(pool, q) for q in scores]
    return grade(list(zip(pick(a), pick(b), strict=True)), t)


def panels(source, others):
    for s, j, c, w, a, b, t in cases(source):
        yield s, j, 'source', c, w, a, b, t
    for s, j, level, c, a, b, t in archive(others):
        yield s, j, level, c, w, a, b, t


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    for s, j, level, *args in panels(Path(sys.argv[1]), Path(sys.argv[2])):
        print(s, j, level, *ablate(*args), flush=True)
        if len(sys.argv) > 3:
            np.savez(Path(sys.argv[3])/f'{s}_{j}_{level}.npz',
                     **dict(zip(('c','w','a','b','t'), args, strict=True)))
