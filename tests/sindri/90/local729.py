"""Locate weak-penalty residuals and a common-fit comparator on stored traces."""
from pathlib import Path
import sys
import numpy as np
from penalty729 import captures, estimates, nearest, paths, points

RESIDUALS = {(7200104, '90'): 133, (7200104, '70'): 133,
             (7240104, '30'): 88, (7270104, 'late'): 109, (7270104, '30'): 91}


def audit(q, files):
    seen = set()
    for key, y, z, native, ref, n in captures(q, files):
        if key not in RESIDUALS:
            continue
        seen.add(key)
        j = RESIDUALS[key]
        pred = dict(estimates(q, y, z))
        assert 0 <= j < n
        raw = nearest(q, np.array([y[j], z[j]]))
        assert native[j] == raw[0]
        print(*key, j, 'truth', ref[j], 'raw', raw.tolist(),
              'predictions', [int(out[j]) for out in pred.values()])
        for level, g, h in zip((4, 1, 0), paths(q, y), paths(q, z), strict=True):
            a, b = y[j]/g[j], z[j]/h[j]
            v = (a+2*b)/3
            choices = nearest(q, np.array([a, b, v]))
            keep = raw[0] == raw[1] and min(g[j], h[j]) >= .90
            assert pred['independent', level][j] == (raw[0] if keep else choices[-1])
            dist = abs(v-q)**2
            margin = np.delete(dist, ref[j]).min()-dist[ref[j]]
            print(level, g[j], h[j], choices.tolist(), bool(keep), round(float(margin), 8))
    assert seen == set(RESIDUALS)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    audit(points(Path(sys.argv[1])), list(map(Path, sys.argv[2:])))
