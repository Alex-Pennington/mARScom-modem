"""First-block C12800US fit decomposition. Scratch 712/713 records only."""
import json
from pathlib import Path
import sys
import numpy as np
from local713 import estimate
from refit712 import points, nearest, fit

RADII = (4, 8, 16)
TARGETS = {(7130103, '65'): (105, 126), (7130104, '75'): (110,)}


def terms(y, p, radius):
    # Fit on rows within radius, excluding every row that uses the test label.
    k = np.arange(len(p))
    ix = k[1:-1]
    x = np.lib.stride_tricks.sliding_window_view(p, 3)
    dist = abs(k[:, None]-ix)
    w = ((dist > 1) & (dist <= radius)).astype(float)
    design = (w @ (x.conj()[:, :, None]*x[:, None, :]).reshape(len(ix), 9)).reshape(-1, 3, 3)
    rhs = w @ (x.conj()*y[1:-1, None])
    beta = np.linalg.solve(design+2*np.eye(3), (rhs+[0, 2, 0])[..., None])[..., 0]
    beta[[0, -1]] = [0, 1, 0]
    left, center, right = beta.T
    assert np.min(abs(center)) > .25
    parts = np.array([y/center, -left*np.roll(p, 1)/center, -right*np.roll(p, -1)/center])
    for j in (105, 110, 126):
        rows = np.flatnonzero(w[j])
        b = np.linalg.lstsq(np.vstack((x[rows], np.sqrt(2)*np.eye(3))),
                            np.r_[y[ix[rows]], 0, np.sqrt(2), 0], rcond=None)[0]
        assert abs(b-beta[j]).max() < 1e-10
    if radius == 8:
        assert abs(parts.sum(axis=0)-estimate(y, p, 1)).max() < 1e-10
    return parts


def cases(q, path):
    rows = [json.loads(s) for s in path.read_text().splitlines()]
    assert len(rows) == len({row['pcm'] for row in rows})
    for row in rows:
        e = row['whole']
        assert e == row['stream'] and e['ok'] and e['clean'] and e['eom']
        u, v, p, r, _ = np.array(e['samples']).T
        y = p+u+1j*(r+v)
        native = fit(q, e['samples'])[0]
        if row['label'] == 'full':
            assert e['exact']
            ref, seed = native, row['seed']
        assert seed == row['seed']
        n = min(e['bits']//6, 256)
        assert np.flatnonzero(native[:n] != ref[:n]).tolist() == e['bad_symbols']
        assert sum(int(v).bit_count() for v in native[:n]^ref[:n]) == e['errors']
        yield (seed, row['label']), y, native, ref, n


def tally(out, native, ref, n):
    before = native[:n] != ref[:n]
    after = out[:n] != ref[:n]
    return [sum(int(v).bit_count() for v in out[:n]^ref[:n]),
            before.any() and not after.any(), after.any() and not before.any(),
            (after & ~before).sum(), (out[n:] != native[n:]).sum()]


def audit(q, path):
    totals = np.zeros((5, 5), dtype=int)
    oracle = np.zeros((3, 5), dtype=int)
    for key, y, native, ref, n in cases(q, path):
        predictions = []
        for i, h in enumerate(RADII):
            for kind, labels in [('native', native), ('control', ref)]:
                if kind == 'control' and not (native[:n] != ref[:n]).any():
                    continue
                assert kind == 'native' or n == 256
                parts = terms(y, q[labels], h)
                out = nearest(q, parts.sum(axis=0))
                if kind == 'native':
                    predictions.append(out)
                else:
                    oracle[i] += tally(out, native, ref, n)
                for j in TARGETS.get(key, ()):
                    center, left, right = parts[:, j]
                    z = np.array([y[j], center, center+left, center+right, center+left+right])
                    # Positive distance margin means the sent point wins.
                    d = abs(z[:, None]-q)**2
                    m = np.delete(d, ref[j], axis=1).min(axis=1)-d[:, ref[j]]
                    print(key[0], j, h, kind, ref[j], *nearest(q, z), *np.round(m, 6))
        a, b, c = predictions
        # No intact labels or source positions enter these two votes.
        agree = np.where((a == b) & (b == c), b, native)
        majority = np.where((a == b) | (a == c), a, np.where(b == c, b, native))
        for row, out in zip(totals, [a, b, c, agree, majority], strict=True):
            row += tally(out, native, ref, n)
    print(path.name, 'control', oracle.tolist(), 'native', totals.tolist())


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    for name in sys.argv[2:]:
        audit(points(Path(sys.argv[1])), Path(name))
