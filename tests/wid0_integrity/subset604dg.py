# SPDX-License-Identifier: GPL-3.0-or-later
"""Bound fixed-pair sensitivity to arbitrary versus contiguous fit omissions."""
from itertools import combinations
from math import comb
from omit604df import gaps, Path, sys, np, CALLS


def direct(mat, energy, drop):
    keep = np.ones(len(energy), dtype=bool)
    keep[list(drop)] = False
    scores = (mat[:, keep].sum(1)/energy[keep].sum(0)).max(1)
    return scores[1]-scores[0]


def bounds(mat, energy, k):
    n = len(energy)
    assert 1 < k < n and np.all(energy > 0)
    indices = np.fromiter((i for s in combinations(range(n), k) for i in s),
                          dtype=np.int32, count=k*comb(n, k)).reshape(-1, k)
    delta = np.empty(len(indices))
    for i in range(0, len(indices), 4096):
        block = indices[i:i+4096]
        den = energy.sum(0)-energy[block].sum(1)
        values = (mat.sum(1)[:, None, :]-mat[:, block].sum(2))/den
        delta[i:i+len(block)] = np.diff(values.max(2), axis=0)[0]
    contiguous = indices[:, -1]-indices[:, 0] == k-1
    assert contiguous.sum() == n-k+1 and np.isfinite(delta).all()
    for selected in (np.arange(len(indices)), np.flatnonzero(contiguous)):
        v = delta[selected]
        for i in (v.argmin(), v.argmax()):
            assert abs(direct(mat, energy, indices[selected[i]])-v[i]) < 1e-12
        yield len(v), int((v < -1e-12).sum()), int((abs(v) <= 1e-12).sum()), float(v.min())


def report(d):
    for seed in CALLS:
        with np.load(d/f'df-{seed}-0.npz') as z:
            mat, e = z['mat'], z['energy']
        if seed != 4906577:
            with np.load(d/f'df-{seed}-1.npz') as z:
                np.testing.assert_array_equal(z['mat'], mat)
                np.testing.assert_array_equal(z['energy'], e)
        assert len(e) == 26 and min(gaps(mat, e)[1]) > 1e-12
        rows = [list(bounds(mat, e, k)) for k in range(2, 7)]
        for i in (0, 1):
            print(seed, ('any', 'run')[i], 'reversals', [r[i][1] for r in rows],
                  'ties', sum(r[i][2] for r in rows),
                  'minimum', [round(r[i][3], 9) for r in rows], flush=True)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    report(Path(sys.argv[1]))
