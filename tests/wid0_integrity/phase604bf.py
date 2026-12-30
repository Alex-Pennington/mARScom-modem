# SPDX-License-Identifier: GPL-3.0-or-later
"""Necessary conditions with within-finger phase products and raw energy."""
from exact604be import np, Path, sys, data, blind, digits, encode, transfer, solve


def features(corr, pool):
    z = corr[np.arange(40), :, digits(pool)]
    energy = np.sum(np.abs(z)**2, axis=1)
    pair = np.zeros_like(energy)
    for lag in range(1, 9):
        pair += (9-lag)*(z[:, lag:]*z[:, :-lag].conj()).real.sum(axis=1)
    return np.hstack((energy, pair/36))


def direct(corr, word):
    z = np.stack([corr[j, :, k] for j, k in enumerate(encode(word))])
    q = np.zeros((2, z.shape[1]))
    for i, x in enumerate(z):
        q[0] += x.real**2+x.imag**2
        for j in range(max(0, i-8), i):
            q[1] += (9-i+j)*(x.real*z[j].real+x.imag*z[j].imag)/36
    return q.ravel()


def block(corr, used, t):
    words = blind(corr, used)
    pool = words[(words != t).any(1)]
    ref = direct(corr, t)
    scale = ref[:corr.shape[1]].mean()
    assert scale > 0
    diff = (features(corr, pool)-ref)/scale
    return diff, [(corr, v, ref, scale) for v in pool]


def bound(blocks):
    d = np.vstack([x for x, _ in blocks])
    items = [r for _, rows in blocks for r in rows]
    mix, weights, lo, hi = solve(d)
    counts = np.rint(1e7*mix).astype(int)
    active = np.flatnonzero(counts)
    check = np.zeros_like(weights)
    for i in active:
        c, v, ref, scale = items[i]
        row = (direct(c, v)-ref)/scale
        np.testing.assert_allclose(row, d[i], rtol=1e-10, atol=1e-12)
        check += row*int(counts[i])
    lower = check.min()/counts.sum()
    assert abs(lower-lo) < 1e-5 and lower <= hi+1e-10
    assert np.isclose(weights.sum(), 1) and weights.min() >= 0
    return float(lower), float(hi), len(active)


def report(source, archive):
    base = []
    for s, j, c, u, _, t in data(source):
        base.append(block(c, u, t))
        print(s, j, *bound(base[-1:]), flush=True)
    for name, rows in [('discovery', base[:3]), ('control', base[3:]), ('all', base)]:
        print(name, *bound(rows), flush=True)
    groups = {-3: [], 8: []}
    for s, j, level, c, u, t in transfer(archive):
        rows = groups[level]
        rows.append(block(c, u, t))
        print(s, j, level, *bound(rows[-1:]), flush=True)
    for level, rows in groups.items():
        print('separate', level, *bound(rows), flush=True)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    report(Path(sys.argv[1]), Path(sys.argv[2]))
