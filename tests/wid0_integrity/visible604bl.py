# SPDX-License-Identifier: GPL-3.0-or-later
"""Rank of the punctured convolutional code versus actual list visibility."""
from collections import Counter
from windows604bk import np, Path, sys, cached, windows, digits
from exact604be import encode


def generator():
    basis = np.eye(40, dtype=int)
    coded = digits(basis)
    np.testing.assert_array_equal(coded, [encode(v) for v in basis])
    return np.stack((coded//2, coded % 2), axis=2).reshape(40, 80)


def rank(g, keep):
    a = g[:, np.repeat(keep, 2)].copy()
    i = 0
    for col in range(a.shape[1]):
        candidates = np.flatnonzero(a[i:, col])
        if not len(candidates):
            continue
        j = i+candidates[0]
        a[[i, j]] = a[[j, i]]
        rows = np.flatnonzero(a[i+1:, col])+i+1
        a[rows] ^= a[i]
        i += 1
    return i


def visibility(words, t, masks, g):
    assert (words == t).all(1).sum() == 1
    others = words[(words != t).any(1)]
    code = digits(others)
    different = code != digits(t[None])[0]
    check = ((others ^ t)@g % 2).reshape(-1, 40, 2).any(2)
    np.testing.assert_array_equal(different, check)
    distances = different.astype(int)@masks.T
    return distances.min(0), (distances == 1).sum(0)


def report(folder):
    g = generator()
    p = np.arange(40) % 2 == 0
    masks = np.vstack([windows(), p, ~p])
    print('rank', Counter(rank(g, m) for m in masks[:40]),
          [rank(g, m) for m in masks[40:]], rank(g, np.ones(40, bool)))
    for s, j, level, c, w, a, b, t in cached(folder):
        if level == 8:
            for label, words in [('A', a), ('B', b)]:
                d, n = visibility(words, t, masks, g)
                print(s, j, label, sorted(Counter(d[:40].tolist()).items()),
                      d[40:].tolist(), [(int(i), int(n[i])) for i in np.flatnonzero(n)])


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    report(Path(sys.argv[1]))
