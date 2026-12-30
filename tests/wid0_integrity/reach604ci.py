# SPDX-License-Identifier: GPL-3.0-or-later
"""Offline bounds on word coverage. No label-selected word is given to the receiver."""
from predict604ci import Path, sys, np, explained, scores


def splice(ids, truth, bits=40):
    """Minimum errors after taking a circular run from one word and rest from another."""
    z = ((np.asarray(ids)[:, None]^truth) >> np.arange(bits)) & 1
    c = np.cumsum(np.pad(np.tile(z, (1, 2)), ((0, 0), (1, 0))), axis=1)
    # For fixed boundaries the two sources can be minimized independently.
    f = np.array([(c[:, s:s+bits+1]-c[:, s:s+1]).min(axis=0) for s in range(bits)])
    a, b = np.triu_indices(bits, 1)
    loss = f[a, b-a]+f[b, bits-b+a]
    return int(loss.min()), int((loss == loss.min()).sum())


def prefix(ids, truth, q, radius=2):
    # Minimum count in a descending score prefix that allows such a splice.
    order = np.lexsort((ids, q))[::-1]
    lo, hi = 0, len(ids)+1
    while hi-lo > 1:
        mid = (lo+hi)//2
        if splice(ids[order[:mid]], truth)[0] <= radius:
            hi = mid
        else:
            lo = mid
    return hi if hi <= len(ids) else None


def report(d):
    with np.load(d/'predict604ci-0.npz') as a, np.load(d/'predict604ci-1.npz') as b:
        common, i, j = np.intersect1d(a['ids'], b['ids'], return_indices=True)
        np.testing.assert_array_equal(a['stats'][i], b['stats'][j])
        np.testing.assert_array_equal(a['energy'], b['energy'])
        print('shared', len(common))
        for arm, (data, idx) in enumerate(((a, i), (b, j))):
            ids, t = data['ids'], int(data['truth'])
            x, e = data['stats'], data['energy']
            only, = np.setdiff1d(ids, common)
            u, = np.flatnonzero(ids == only)
            assert t not in ids and len(x) == len(ids)+1
            print('arm', arm, 'unique errors', (int(only)^t).bit_count(), 'splice', splice(ids, t))
            normal = explained(x).sum(1)/e.sum(0)
            paired = (explained(x[:, [0, -1]]).sum(1)+explained(x[:, :-1]+x[:, 1:]).sum(1))/(2*e.sum(0))
            for name, offsets in dict(native=normal, paired=paired, **scores(x, e)).items():
                values = offsets.max(1)
                q = values[:-1]
                best = idx[np.argmax(q[idx])]
                print(name, 'inserted margin', round(float(values[-1]-q.max()), 9),
                      'unique rank', 1+(q > q[u]).sum(), 'shared errors', (int(ids[best])^t).bit_count(),
                      'prefix', prefix(ids, t, q) if name in ('native', 'mean') else '-', flush=True)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    report(Path(sys.argv[1]).resolve())
