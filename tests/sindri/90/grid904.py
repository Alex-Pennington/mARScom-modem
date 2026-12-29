"""Compare the four known alternatives without changing native selection."""
from pathlib import Path
from random import Random
import sys

import numpy as np

from joint878 import costs
from noise774 import local
from paths886 import scale_channel

BITS = ((), (1079,), (1157,), (1079,1157))


def run(bundle):
    with local(bundle) as (a, ns):
        for a.seed in (9010104, 9020101):
            a.truth = Random(a.seed).randbytes(240)
            waves = []
            for subset in BITS:
                data = bytearray(a.truth)
                for j in subset:
                    data[j//8] ^= 1 << (j%8)
                waves.append(ns['render'](data))
            delay = scale_channel(ns, 855)(waves[0], 'delay')
            values = costs(np.asarray(waves, dtype=float),
                           np.asarray([waves[0], delay], dtype=float))
            assert values.shape == (4,2) and np.isfinite(values).all()
            for label, v in zip(('intact','delay'), values.T, strict=True):
                print(a.seed, label, 'rival minus truth', *(round(x-v[0]) for x in v[1:]))
                print('interaction', round(v[3]-v[1]-v[2]+v[0], 3))


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    run(Path(sys.argv[1]).resolve())
