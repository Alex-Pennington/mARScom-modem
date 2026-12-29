"""How far do the frozen midpoint rivals exclude arbitrary split weights?"""
from pathlib import Path
import sys
from unittest.mock import patch

import numpy as np
from scipy.optimize import linprog

from cone993 import cheapest, encode, flip, read, unpack
import scale995


def pool(truth, rows):
    cuts = []
    coded = np.array(list(encode(truth)))
    def capture(ref, x, weights):
        gap, bits, vec = cheapest(ref, x, weights)
        rival = np.array(list(encode(flip(ref, bits))))
        per_bit = (2*(rival-coded)[:,None]*rows).reshape(1920,2,4).sum(axis=1)
        outside = per_bit[:630].sum()+per_bit[720:].sum()
        cumulative = np.vstack([np.zeros(4,dtype=int),per_bit[630:720].cumsum(axis=0)])
        left = cumulative[1:-1]
        cuts.append(np.column_stack([left, cumulative[-1]-left, np.full(89,outside)]))
        assert cuts[-1][44].tolist() == vec
        return gap, bits, vec
    with patch.object(scale995, 'cheapest', capture):
        assert scale995.solve([(truth, scale995.design(rows))]) is None
    return np.stack(cuts,axis=1)


def exclude(cuts):
    # Normalize each weight by eight and include the constant exterior term.
    mat = 8*cuts[:,:8]+cuts[:,8:9]
    n = len(mat)
    r = linprog([0]*n+[1], A_ub=np.column_stack([mat.T,-np.ones(8)]),
                b_ub=np.zeros(8), A_eq=[[1]*n+[0]], b_eq=[1],
                bounds=[(0,None)]*n+[(None,None)])
    assert r.success
    if r.fun >= -1e-8:
        return False
    for scale in range(1,100001):
        a = np.rint(scale*r.x[:-1]).astype(np.int64)
        if min(a) >= 0 and max(a @ mat) < 0:
            return True
    print('unverified', r.fun, max(a @ mat))
    return False


def run(held, cache):
    for i in (0,1):
        key = f'9680101-{i}'
        truth, v = read(held, key)
        cuts = pool(truth, unpack((cache/key).read_bytes(), v)[:3840])
        blocked = [j for j,c in enumerate(cuts,631) if exclude(c)]
        assert 675 in blocked
        print(key, cuts.shape, len(blocked), blocked, flush=True)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    run(*map(Path, sys.argv[1:]))
