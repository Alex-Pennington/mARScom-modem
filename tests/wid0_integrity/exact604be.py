# SPDX-License-Identifier: GPL-3.0-or-later
"""Exact lower witnesses for blind lists on archived WID 0 correlations."""
from fractions import Fraction
from expand604bd import Path, sys, np, blind, data, score, direct, solve
from labels604ao import RANKS, rescore, digits


def encode(bits):
    assert len(bits) == 40 and all(b in (0, 1) for b in bits)
    out = [None]*80
    for j in range(40):
        reg = sum(int(bits[(j-k) % 40]) << k for k in range(7))
        for b, mask in enumerate((109, 79)):
            out[(11*(2*j+b)) % 80] = (reg & mask).bit_count() % 2
    return [2*a+b for a, b in zip(out[::2], out[1::2])]


def powers(corr):
    """Integer power table in units of 1/scale**2, exact for finite binary64."""
    assert corr.dtype == np.complex128 and np.isfinite(corr).all()
    ratios = [float(x).as_integer_ratio() for z in corr.flat for x in (z.real, z.imag)]
    scale = max(d for _, d in ratios)
    squares = [(n*(scale//d))**2 for n, d in ratios]
    return np.array([a+b for a, b in zip(squares[::2], squares[1::2])],
                    dtype=object).reshape(corr.shape), scale


def lower(ref, rows, counts):
    assert len(rows) == len(counts) > 0 and all(c > 0 for c in counts)
    assert all(r > 0 for r in ref)
    ratios = []
    for j, r in enumerate(ref):
        total = sum(int(c)*int(row[j]) for c, row in zip(counts, rows))
        ratios.append(Fraction(total, sum(map(int, counts))*int(r))-1)
    return min(ratios)


def check(corr, used, t):
    words = blind(corr, used)
    pool = words[(words != t).any(1)]
    mix, _, lo, hi = solve(score(corr, pool)/direct(corr, t)-1)
    counts = np.rint(10_000_000*mix).astype(np.int64)
    ix = np.flatnonzero(counts)
    power, _ = powers(corr)

    def components(word):
        coded = encode(word)
        np.testing.assert_array_equal(coded, digits(word[None])[0])
        return [sum(int(power[i, j, d]) for i, d in enumerate(coded))
                for j in range(power.shape[1])]

    margin = lower(components(t), [components(pool[k]) for k in ix], counts[ix])
    assert abs(float(margin)-lo) < 1e-5 and float(margin) <= hi+1e-10
    return len(words)-len(pool), len(pool), len(ix), margin > 0, float(margin), float(hi)


def transfer(folder):
    for seed, j in RANKS:
        for level in (-3, 8):
            with np.load(folder/f'{seed}-{level}-{j}-0.npz', allow_pickle=False) as x:
                c, u, t = (x[k] for k in ('corr', 'used', 'bits'))
                np.testing.assert_array_equal(rescore(c, u, x['labels']), x['scores'])
            yield seed, j, level, c, u, t


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    seen = set()
    for seed, j, c, u, _, t in data(Path(sys.argv[1])):
        seen.add(seed)
        print(seed, j, 'source', *check(c, u, t), flush=True)
    for seed, j, level, c, u, t in transfer(Path(sys.argv[2])):
        assert seed not in seen
        print(seed, j, level, *check(c, u, t), flush=True)
