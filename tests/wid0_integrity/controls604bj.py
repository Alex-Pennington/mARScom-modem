# SPDX-License-Identifier: GPL-3.0-or-later
"""Pair native low and high controls using the same fixed discovery weights."""
from split604bj import np, Path, sys, evaluate, grade, fitted, proposals
from labels604ao import rescore, RANKS
from best604ap import best, paths


def archive(folder):
    for seed, j in RANKS:
        for level in (-3, 8):
            with np.load(folder/f'{seed}-{level}-{j}-0.npz', allow_pickle=False) as x:
                c, u, labels, t = [x[k] for k in ('corr', 'used', 'labels', 'bits')]
                native = rescore(c, u, labels)
                np.testing.assert_array_equal(native, x['scores'])
            if level == -3:
                low = t.copy()
            else:
                np.testing.assert_array_equal(t, low)
            center = np.zeros_like(u)
            center[:, u.shape[1]//2] = True
            a, b = rescore(c, center, labels).reshape(40, 2).T/2
            first = paths(np.column_stack((a+b, a-b, b-a, -a-b)), width=24)[0]
            second = proposals(c, u, best(native), 24)
            yield seed, j, level, c, first, second, t


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    rows, w = fitted(Path(sys.argv[1]))
    seen = {row[0] for row in rows}
    for s, j, level, c, a, b, t in archive(Path(sys.argv[2])):
        assert s not in seen
        pairs = evaluate(c, w, a, b, np.arange(40) % 2 == 0)
        print(s, j, level, *[int((z == t).all(1).sum()) for z in (a,b)], *grade(pairs, t), flush=True)
