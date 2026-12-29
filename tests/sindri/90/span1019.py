"""All repeat quantization intervals for the 1016 fixed competitor."""
from pathlib import Path
import sys
import numpy as np

from closed1013 import closest, encode, records
from quant1018 import bounds


def run(cache):
    data = {}
    for key, truth, v, rows in records(cache):
        signs = np.array([1-2*b for b in encode(truth)])
        data[key] = v[:3840]*signs, rows[:3840]*signs[:, None]
    key = '10030102-noise'
    cost, bits = closest(2*data[key][0][:, None], 678, 720, [1])
    indices = np.flatnonzero(list(encode([int(i in bits) for i in range(1920)])))
    assert cost == -12 and len(indices) == 18
    for name, (signed, repeats) in data.items():
        x = repeats[indices]
        low, high = zip(*(bounds(row) for row in x))
        print(name, 'observed', 2*signed[indices].sum(),
              'before sum clip', 2*x.sum(), 'saturated', (abs(x) == 127).sum(),
              'outer bounds', 2*sum(low), 2*sum(high))
        if name == key:
            assert np.all(x.sum(axis=1) == signed[indices])
            assert 2*x.sum() == cost
            # For unsaturated nonzero samples, midpoint within the signed bin.
            print('midpoint', 2*x.sum()+np.sign(x).sum())


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    run(Path(sys.argv[1]))
