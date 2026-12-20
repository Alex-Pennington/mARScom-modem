"""HF primer section 12. Use the published decimal channel as given."""
import os
for key in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','BLIS_NUM_THREADS'):
    os.environ[key] = '1'
import sys
import json
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "pylib"))
import numpy as np


def trial(db, seed):
    h = np.array([.868, .434, -.241])
    H = np.zeros((9, 7))
    for j in range(7):
        H[j:j+3, j] = h
    target = np.eye(9)[3]
    variance = 0.5 * 10**(-db/10)
    zf = np.linalg.pinv(H) @ target
    mm = np.linalg.solve(H.T @ H + variance*np.eye(7), H.T @ target)
    if db == 10:
        for w, ref in [(zf,[.042,-.071,.107,1.007,-.389,.366,-.181]),
                       (mm,[.059,-.105,.157,.903,-.307,.295,-.138])]:
            if not np.allclose(w, ref, atol=.000501, rtol=0):
                raise AssertionError(f"Unexpected equaliser coefficients: {w}")
    n = 200000
    rng = np.random.Generator(np.random.PCG64(seed))
    s = 2.0*rng.integers(0, 2, n+8, dtype=np.int64)-1
    y = np.convolve(s,h) + np.sqrt(variance)*rng.standard_normal(n+10)
    truth = s[5:5+n] > 0
    def errors(x):
        if not np.isfinite(x).all():
            raise ValueError('Nonfinite signal')
        return (x >= 0) != truth
    raw = errors(y[5:5+n])
    a,b = [errors(np.convolve(y,w)[8:8+n]) for w in (zf,mm)]
    return dict(db=db, seed=seed, bits=n, raw=int(raw.sum()), zf=int(a.sum()),
                mmse=int(b.sum()), zf_only=int((a & ~b).sum()), mmse_only=int((b & ~a).sum()))


if __name__ == '__main__':
    db, seed, out = sys.argv[1:]
    with (Path(out)/'result.json').open('x') as f:
        print(json.dumps(trial(int(db),int(seed)),sort_keys=True),file=f)
