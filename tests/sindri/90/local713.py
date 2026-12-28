"""Shadow local channel fits. No reference samples in the estimator."""
import json
from pathlib import Path
import sys
import numpy as np
from refit712 import points, fit, nearest


def estimate(y, p, taps):
    # Regression on native decisions within eight symbols of each observation.
    # Exclude the center and any row whose predictor contains that decision.
    offsets = np.arange(-taps, taps+1)
    k = np.arange(len(p))
    keep = (k >= taps) & (k < len(p)-taps)
    ix = k[keep]
    x = p[ix[:, None]+offsets]
    distance = abs(ix[None, :]-k[:, None])
    mask = ((distance > taps) & (distance <= 8)).astype(float)
    gram = np.einsum('ij,jk,jl->ikl', mask, x.conj(), x)
    rhs = mask @ (x.conj()*y[ix, None])
    # Two unit-energy observations of the identity channel as a fixed prior.
    gram += 2*np.eye(len(offsets))
    rhs[:, taps] += 2
    weights = np.linalg.solve(gram, rhs[..., None])[..., 0]
    assert np.max(abs(np.einsum('ijk,ik->ij', gram, weights)-rhs)) < 1e-9
    assert abs(weights[:, taps]).min() > .25
    residual = y.copy()
    for i, offset in enumerate(offsets):
        if offset:
            residual[ix] -= weights[ix, i]*p[ix+offset]
    result = np.where(keep, residual/weights[:, taps], y)
    # Independent augmented least-squares check, including both edges.
    for j in (1, 50, 87, 126, 254):
        rows = [l for l in range(taps, len(y)-taps) if taps < abs(l-j) <= 8]
        design = np.array([[p[l+b] for b in offsets] for l in rows])
        prior = np.sqrt(2)*np.eye(len(offsets))
        beta = np.linalg.lstsq(np.vstack((design, prior)),
                               np.r_[y[rows], prior[:, taps]], rcond=None)[0]
        value = (y[j]-sum(b*p[j+d] for b, d in zip(beta, offsets) if d))/beta[taps]
        assert abs(result[j]-value) < 1e-10
    return result


def run(q, path):
    totals = np.zeros((2, 5), dtype=int)
    oracle = np.zeros(4, dtype=int)
    for line in path.read_text().splitlines():
        row = json.loads(line)
        e = row['whole']
        assert e == row['stream']
        u, v, p, r, _ = np.array(e['samples']).T
        y = p+u+1j*(r+v)
        native = fit(q, e['samples'])[0]
        predicted = [estimate(y, q[native], t) for t in (0, 1)]
        if row['label'] == 'full':
            assert e['exact']
            truth, seed = native, row['seed']
        assert seed == row['seed']
        n = min(e['bits']//6, 256)
        bad = native[:n] != truth[:n]
        assert np.flatnonzero(bad).tolist() == e['bad_symbols']
        for t, z in enumerate(predicted):
            out = nearest(q, z)
            wrong = out[:n] != truth[:n]
            totals[t] += [sum(int(k).bit_count() for k in out[:n]^truth[:n]),
                          bad.any() and not wrong.any(), not bad.any() and wrong.any(),
                          (wrong & ~bad).sum(), (out[n:] != native[n:]).sum()]
            if t and (wrong & ~bad).any():
                print(seed, row['label'], 'introduced', np.flatnonzero(wrong & ~bad).tolist())
            if seed == 7130103 and row['label'] == '65':
                print(t, 'at 126', z[126], out[126], 'target', truth[126])
        # Explanatory control only. Full payloads have the same sent first block.
        if n == 256 and bad.any():
            alt = nearest(q, estimate(y, q[truth], 1))
            changed = alt != truth
            if (changed & wrong & ~bad).any():
                print(seed, row["label"], "persistent", np.flatnonzero(changed & wrong & ~bad).tolist())
            oracle += [sum(int(k).bit_count() for k in alt^truth), not changed.any(),
                       (changed & ~bad).sum(), (changed & wrong & ~bad).sum()]
            if seed == 7130103 and row['label'] == '65':
                print('intact predictors at 105 and 126', alt[[105,126]], truth[[105,126]])
    print(path.name, totals.tolist(), 'intact predictors', oracle.tolist())


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    for name in sys.argv[2:]:
        run(points(Path(sys.argv[1])), Path(name))
