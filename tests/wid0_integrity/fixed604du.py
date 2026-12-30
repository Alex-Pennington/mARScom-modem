# SPDX-License-Identifier: GPL-3.0-or-later
"""Two fixed rankings and a one-dimensional necessary condition over saved grids."""
from family604dt import np, CASES, Path, sys, matrix
from mix604ds import data


def limits(a, b, tolerance=1e-8):
    # All rows are truth minus rival. Solve (1-w)*a+w*b > tolerance.
    assert a.shape == b.shape and np.isfinite(a).all() and np.isfinite(b).all()
    delta = b-a
    if ((delta == 0) & (a <= tolerance)).any():
        return np.inf, -np.inf
    nonzero = delta != 0
    t = (tolerance-a[nonzero])/delta[nonzero]
    signs = delta[nonzero]
    return t[signs > 0].max(initial=0.), t[signs < 0].min(initial=1.)


def summary(diff, words, i):
    other = words[:i]+words[i+1:]
    k = diff.argmin()
    return (1+int((diff < 0).sum()), round(float(diff[k]), 9),
            (other[k]^words[i]).bit_count() if diff[k] < 0 else 0)


def report(d):
    lo, hi = 0., 1.
    for seed, (blocks, _) in CASES.items():
        for j in blocks:
            words, _, i = data(d, seed, j)
            g = matrix(d, seed, j)
            mean, fit = g[:, 2:].mean(1), g[:, 1]
            balanced, equal = (mean+fit)/2, g.mean(1)
            a, b = limits(mean, fit)
            print(seed, j, summary(balanced, words, i), summary(equal, words, i),
                  round(a, 9), round(b, 9))
            lo, hi = max(lo, a), min(hi, b)
    print('intersection', lo, hi)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    report(Path(sys.argv[1]))
