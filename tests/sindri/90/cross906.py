"""Transfer the two fixed 904 positions to three unused payload/noise pairings."""
from pathlib import Path
from random import Random
import sys

import numpy as np

from grid904 import BITS, costs, local, scale_channel


def run(bundle):
    with local(bundle) as (a, ns):
        for payload in (9010104, 9060101):
            a.truth = Random(payload).randbytes(240)
            waves = []
            for positions in BITS:
                alt = bytearray(a.truth)
                for j in positions:
                    alt[j//8] ^= 1 << (j%8)
                waves.append(ns['render'](alt))
            draws = [9060101] if payload == 9010104 else [9010104, 9060101]
            signals = []
            for a.seed in draws:
                pcm = scale_channel(ns, 855)(waves[0], 'delay')
                signals.append(pcm)
                row = ns['compare'](pcm, *ns['observe'](pcm, 1920))
                print(payload, a.seed, row['clean'], row['errors'], row['test'],
                      row['selected'] == ns['digest'](a.truth))
            values = costs(np.asarray(waves, dtype=float), np.asarray(signals, dtype=float))
            assert values.shape == (4,len(draws)) and np.isfinite(values).all()
            for seed, v in zip(draws, values.T, strict=True):
                print(payload, seed, 'rival minus truth', *(round(x-v[0]) for x in v[1:]))


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    run(Path(sys.argv[1]).resolve())
