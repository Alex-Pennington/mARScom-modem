"""Check exact nonpositive bounds where strict split certificates were absent."""
from collections import defaultdict
from pathlib import Path
import sys

import numpy as np
from scipy.optimize import linprog

from extend997 import run


def check(cuts):
    mat = 8*cuts[:,:8]+cuts[:,8:9]
    n = len(mat)
    # Seek a combination with all coordinates nonpositive, maximizing
    # negativity across the coordinates. A simplex vertex proposes ratios.
    r = linprog(mat.sum(axis=1), A_ub=mat.T, b_ub=np.zeros(8),
                A_eq=[[1]*n], b_eq=[1])
    if not r.success:
        return 'open'
    for scale in range(1,100001):
        a = np.rint(scale*r.x).astype(np.int64)
        if min(a) < 0 or not any(a):
            continue
        vec = a @ mat
        if max(vec) <= 0:
            # Verify in unbounded integers directly from the original vectors.
            total = [sum(int(k)*int(v) for k,v in zip(a,col,strict=True))
                     for col in cuts.T]
            assert 8*max(total[:8])+total[8] == int(max(vec)) <= 0
            if max(vec) < 0:
                return 'strict'
            if max(vec[:4]) < 0 or max(vec[4:]) < 0:
                return 'strict if both halves used'
            return 'nonpositive'
    return 'open'


def assess(held, cache):
    for i in (0,1):
        cuts, left = run(held, cache, i)
        assert len(left) == (49,47)[i]
        groups = defaultdict(list)
        for j in left:
            groups[check(cuts[j-631])].append(j)
        for name, indices in groups.items():
            print(i, name, len(indices), indices)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    assess(*map(Path, sys.argv[1:]))
