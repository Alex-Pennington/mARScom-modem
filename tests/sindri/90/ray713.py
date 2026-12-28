"""Bound gain-only corrections using intact labels for diagnosis, never for estimation."""
import json
from pathlib import Path
import sys
import numpy as np
from refit712 import fit, nearest, points


def intervals(q, y, ref):
    # Require ||t*y-a||^2 <= ||t*y-b||^2 for every alternative b and t>0.
    a = q[ref, None]
    slope = 2*((q-a)*y[:, None].conj()).real
    rhs = abs(q)**2-abs(a)**2
    assert not np.any((slope == 0) & (rhs < 0))
    cross = np.divide(rhs, slope, out=np.zeros_like(rhs), where=slope != 0)
    lo = np.maximum(0, np.where(slope < 0, cross, -np.inf).max(axis=1))
    hi = np.where(slope > 0, cross, np.inf).min(axis=1)
    good = hi > lo
    assert (abs(hi-lo) > 1e-8).all()
    mid = (lo+np.where(np.isfinite(hi), hi, lo+2))/2
    assert np.array_equal(nearest(q, y[good]*mid[good]), ref[good])
    # Check two conflicting half-lines, or one nonpositive upper bound.
    for j in np.flatnonzero(~good):
        b = np.argmin(np.where(slope[j] > 0, cross[j], np.inf))
        assert slope[j,b] > 0 and cross[j,b] == hi[j]
        if hi[j] > 0:
            c = np.argmax(np.where(slope[j] < 0, cross[j], -np.inf))
            assert slope[j,c] < 0 and cross[j,c] > cross[j,b]
        # Independent check at the best nonnegative scale for the target point.
        t = max(0., (q[ref[j]]/y[j]).real)
        d = abs(t*y[j]-q)
        assert d.min() < d[ref[j]]
    return lo, hi


def passes(q, y, initial):
    labels = initial
    w = np.ones(17)
    w[8] = 0
    for _ in range(3):
        p = q[labels]
        g = np.convolve((y*p.conj()).real, w, 'same')/np.convolve(abs(p)**2, w, 'same')
        assert g.min() > 0
        labels = nearest(q, y/g)
        yield labels


def audit(q, path):
    total = np.zeros(6, dtype=int)
    history = np.zeros((3, 5), dtype=int)
    for line in path.read_text().splitlines():
        row = json.loads(line)
        e = row['whole']
        assert e == row['stream']
        u, v, p, r, _ = np.array(e['samples']).T
        y = p+u+1j*(r+v)
        native, first, _ = fit(q, e['samples'])
        seq = list(passes(q, y, native))
        assert np.array_equal(first, seq[0])
        if row['label'] == 'full':
            assert e['exact']
            ref = native
            seed = row['seed']
        assert seed == row['seed']
        n = min(e['bits']//6, 256)
        truth = ref[:n]
        bad = native[:n] != truth
        assert np.flatnonzero(bad).tolist() == e['bad_symbols']
        lo, hi = intervals(q, y[:n], truth)
        impossible = lo > hi
        assert np.all(~impossible | bad)
        for j in np.flatnonzero(impossible):
            a, b = q[truth[j]], q[native[j]]
            print('infeasible', seed, row['label'], j, y[j], truth[j], native[j], lo[j], hi[j])
            if (seed, row['label'], j) == (7130103, '65', 126):
                assert (truth[j], native[j]) == (42, 46)
                assert a == b.conjugate() and y[j].imag < 0 < a.imag
                assert lo[j] > .90 and hi[j] == 0
                print('phase boundary degrees', np.degrees(np.arctan(y[j].imag/y[j].real)))
        shared = np.maximum(lo[1:], lo[:-1]) > np.minimum(hi[1:], hi[:-1])
        pair = shared & ~impossible[1:] & ~impossible[:-1]
        total += [bad.sum(), impossible.sum(), bad.any(), impossible.any(), pair.sum(), pair.any()]
        for counts, result in zip(history, seq):
            wrong = result[:n] != truth
            assert not np.any(impossible & ~wrong)
            counts += [sum(int(k).bit_count() for k in result[:n]^truth),
                       bad.any() and not wrong.any(), not bad.any() and wrong.any(),
                       (wrong & ~bad).sum(), (result[n:] != native[n:]).sum()]
        if bad.any():
            print(seed, row['label'], int(bad.sum()), int(impossible.sum()), int(pair.sum()))
    print(path.name, total.tolist(), history.tolist())


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    for name in sys.argv[2:]:
        audit(points(Path(sys.argv[1])), Path(name))
