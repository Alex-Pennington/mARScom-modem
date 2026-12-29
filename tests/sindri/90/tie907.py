"""Locate exact soft ties and test the two wrong positions as a joint diagnostic."""
from pathlib import Path
from random import Random
import sys

import numpy as np

from grid904 import costs, local, scale_channel


def run(bundle):
    with local(bundle) as (a, ns):
        for payload, a.seed in ((9060101,9010104), (9070101,9070101)):
            a.truth = Random(payload).randbytes(240)
            waves = []
            for mask in (0, 1, 2, 3):
                data = bytearray(a.truth)
                data[930//8] ^= mask << (930%8)
                waves.append(ns['render'](data))
            signals = [scale_channel(ns, 855)(waves[0], 'delay')]
            if payload == 9060101:
                signals.append(waves[0])
            v = costs(np.asarray(waves, dtype=float), np.asarray(signals, dtype=float))
            assert np.isfinite(v).all()
            for pcm, col in zip(signals, v.T, strict=True):
                raw, soft, clean, variant = ns['observe'](pcm, 1920)
                row = ns['compare'](pcm, raw, soft, clean, variant)
                order = sorted(range(1920), key=lambda j: (abs(soft[j]), j))
                ties = [j for j in order if abs(soft[j]) == abs(soft[order[0]])]
                assert row['test'] == (order[0] if clean and len(ties) == 1 else -1)
                print(payload, clean, row['errors'], row['test'], row['selected'] == row['whole'])
                print('minimum', abs(soft[order[0]]), len(ties), ties[:6],
                      'target', [(soft[j], order.index(j)+1) for j in (930,931)])
                print('rival minus truth', *(round(x-col[0]) for x in col[1:]))


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    run(Path(sys.argv[1]).resolve())
