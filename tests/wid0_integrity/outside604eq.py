# SPDX-License-Identifier: GPL-3.0-or-later
"""Train on neither of the two words being compared."""
from challenge604ep import pools, np, Path, sys, EPS
from fixed604em import components, encoded, evaluate


def matrix(c, words):
    labels = [encoded(int(w)) for w in words]
    out = []
    for lab in labels:
        q = components(c, lab)
        out.append([evaluate(q, w).sum() for w in words])
    return np.array(out)


def compare(s):
    n = len(s)
    assert n > 2 and s.shape == (n, n) and np.isfinite(s).all()
    fit, left, right = np.indices((n, n, n))
    mask = (fit != left) & (fit != right)
    delta = s[:, :, None] - s[:, None, :]
    worst = np.where(mask, delta, np.inf).min(0)
    mean = np.where(mask, delta, 0.).sum(0) / mask.sum(0)
    np.testing.assert_allclose(mean, -mean.T, atol=1e-10)
    np.fill_diagonal(worst, np.inf)
    np.fill_diagonal(mean, np.inf)
    return worst, mean


def winner(m):
    ok = np.flatnonzero((m > EPS).all(1))
    assert len(ok) <= 1
    return int(ok[0]) if len(ok) else None


def report(d):
    for seed, j, c, words, t in pools(d):
        top = words[:8]
        s = matrix(c, top)
        a, b = compare(s)
        x, y = winner(a), winner(b)
        assert x is None or x == y
        print(seed, j, 'rank/errors',
              [(i+1, (int(top[i])^t).bit_count()) if i is not None else None
               for i in (x, y)], 'leader margins', a[0].min(), b[0].min())
        if x is None:
            k = a[0].argmin()
            print('rival', k+1, 'dissent',
                  [i+1 for i in range(len(s)) if i not in (0, k) and s[i, 0]-s[i, k] <= EPS])


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    report(Path(sys.argv[1]))
