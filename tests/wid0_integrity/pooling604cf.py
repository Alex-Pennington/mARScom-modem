# SPDX-License-Identifier: GPL-3.0-or-later
"""Measure the cost of sharing two complex gains across pairs of intervals."""
from interval604ce import observer, kit, capture, build, cases, SEEDS, np, Path, sys


def instrument(f):
    observer(f)
    key = '            const auto prev604=explained;'
    kit.replace(f, key, r'''
            static std::ofstream moments604("moments.bin",std::ios::binary);
            double data604[16] = {aa,bb,ab.real(),ab.imag()};
            for(int j=0;j<3;j++){
                data604[4+4*j]=ay[j].real();
                data604[5+4*j]=ay[j].imag();
                data604[6+4*j]=by[j].real();
                data604[7+4*j]=by[j].imag();
            }
            moments604.write(reinterpret_cast<const char*>(data604),sizeof(data604));
''' + key)


def explained(x):
    """Two-column complex least squares from Gram and correlation entries."""
    aa, bb, re, im = np.moveaxis(x[..., :4], -1, 0)
    ab = re + 1j*im
    det = aa*bb - abs(ab)**2
    assert np.all(det > 0)
    a = x[..., 4::4] + 1j*x[..., 5::4]
    b = x[..., 6::4] + 1j*x[..., 7::4]
    return (bb[..., None]*abs(a)**2 + aa[..., None]*abs(b)**2
            - 2*(a.conj()*ab[..., None]*b).real)/det[..., None]


def pairings(n):
    assert n > 0 and n % 2 == 0
    return {'adjacent': np.arange(n).reshape(-1, 2),
            'distant': np.arange(n).reshape(2, -1).T}


def measure(stats, mat, e, ids, target, emitted):
    np.testing.assert_allclose(explained(stats), mat, rtol=0, atol=1e-10)
    truth, = np.flatnonzero(ids == target)
    rival, = np.flatnonzero(ids == emitted)
    native = mat.sum(1)/e.sum(0)
    fits = {}
    groups = pairings(len(e))
    groups['shifted'] = np.arange(1, len(e)-1).reshape(-1, 2)
    for label, pairs in groups.items():
        left, right = pairs.T
        pooled = explained(stats[:, left]+stats[:, right])
        cost = mat[:, left]+mat[:, right]-pooled
        assert cost.min() >= -1e-10
        fits[label] = native-cost.sum(1)/e.sum(0)
    fits['mean'] = (fits['adjacent']+fits['shifted'])/2
    for label, fit in fits.items():
        winner = int(fit.max(1).argmax())
        q = fit.max(1)
        rank = 1+int((q > q[truth]).sum())
        margin = q[truth]-np.delete(q, truth).max()
        assert abs(margin) > 1e-12
        print(label, 'rank', rank, 'margin', round(float(margin), 9),
              'errors', (int(ids[winner])^target).bit_count(),
              'rival minus truth', round(float(q[rival]-q[truth]), 9),
              'cost truth/rival/winner', (native.max(1)-q)[[truth, rival, winner]].round(9).tolist(),
              'offsets', (fit[[truth, rival, winner]].argmax(1)-1).tolist(), flush=True)


def report(d):
    exe = d/'pooling604cf'
    build(exe, instrument)
    row = list(dict(cases())[f'low-{SEEDS[30126414]}'])
    row[0], row[1] = 30126424, -3
    seen = set()
    for arm, j, delay, old, ids, mat, e, target, emitted, stats in capture(d, exe, row, moments=True):
        assert delay == -10 and old[2] == ([40, 45] if j == 8 else [1, 1])
        print(arm, j, len(ids), flush=True)
        measure(stats, mat, e, ids, target, emitted)
        np.savez(d/f'pooling604cf-{arm}-{j}.npz', stats=stats, mat=mat, energy=e,
                 ids=ids, target=target, emitted=emitted)
        seen.add((arm, j))
    assert seen == {(a, j) for a in (0, 1) for j in (3, 4, 8)}


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    report(Path(sys.argv[1]).resolve())
