"""Separate quantized repeat disagreement from clipping at two 1016 sites."""
from pathlib import Path
import sys

import numpy as np
from closed1013 import closed, encode, records


def run(cache):
    for key, truth, v, rows in records(cache):
        sign = np.array([1-2*b for b in encode(truth)])
        rel = rows[:3840]*sign[:, None]
        soft = rel.sum(axis=1)
        assert np.array_equal(np.clip(soft, -127, 127), v[:3840]*sign)
        for j in (1416, 1417):
            print(key, j, rel[j].tolist(), int(soft[j]), int(v[j]*sign[j]))
        # Replace only these two observations, keeping every other cost fixed.
        for skip in (-1, 0, 1, 2, 3):
            x = sign*v[:3840]
            x[1416:1418] = np.clip(soft[1416:1418] -
                                       (0 if skip < 0 else rel[1416:1418, skip]), -127, 127)
            h = closed((2*x[1356:1440]).tolist())
            print('omit', skip, 'strict', h.total()-h[0], 'ties incl truth', h[0], 'best', min(h))


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    run(Path(sys.argv[1]))
