# SPDX-License-Identifier: GPL-3.0-or-later
"""Compare coherent digit scores before and after bit projection."""
from sparse604bu import np, sys, Path, digits, RANKS, read, rescore, best
from list514 import paths
from rival604br import soft_metric


def coherent(c, used, labels):
    pos = np.arange(40)
    kernel = np.maximum(0, 9-np.abs(pos[:, None]-pos))
    np.fill_diagonal(kernel, 0)
    z = c[pos, :, labels]
    gain = kernel @ z / kernel.sum(1)[:, None]
    return (c * (used*gain.conj())[:, :, None]).real.sum(1)


def project(m):
    a, b, c, d = m.T
    return np.column_stack((np.maximum(a, b)-np.maximum(c, d),
                            np.maximum(a, c)-np.maximum(b, d))).ravel()


def evaluate(m, soft, t):
    np.testing.assert_allclose(project(m), soft, atol=1e-10)
    pool, ds, q = paths(m, width=24)
    np.testing.assert_allclose(q, soft_metric(pool, soft), atol=1e-10)
    i = q.argmax()
    np.testing.assert_array_equal(pool[i], best(soft))
    digit = m[np.arange(40), ds].sum(1)
    assert (np.abs(digit - digit.max()) < 1e-10).sum() == 1
    k = digit.argmax()
    truth = m[np.arange(40), digits(t[None])[0]].sum()
    scale = np.ptp(m, axis=1).sum()
    assert scale > 0
    margins = (digit-truth)/scale
    return (int((pool[i] != t).sum()), int((pool[k] != t).sum()),
            bool((pool == t).all(1).any()), int((margins > 1e-10).sum()),
            float(margins[i]), float(margins[k]))


def report(folder):
    for seed, j in RANKS:
        for arm in (0, 1):
            for level in (-3, 8):
                c, u, t, first, ref = read(folder, seed, level, j, arm)
                if level == 8:
                    np.testing.assert_array_equal(first, ref)
                    np.testing.assert_array_equal(t, stored)
                else:
                    stored = t.copy()
                for name, labels in [('first', first), ('true', ref)]:
                    if level == 8 and name == 'true':
                        continue
                    m = coherent(c, u, labels)
                    a, b, hit, n, x, y = evaluate(m, rescore(c, u, labels), t)
                    print(seed, j, arm, level, name, a, b, int(hit), n,
                          round(100*x, 6), round(100*y, 6), flush=True)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    report(Path(sys.argv[1]))
