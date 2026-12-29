"""Measure joint preference at 930/931 for the six unused score pairs from 911."""
from pathlib import Path
from random import Random
import sys

import numpy as np

from noise774 import local
from paths886 import scale_channel
from taps767 import score


def run(bundle):
    with local(bundle) as (a, ns):
        for payload, a.seed in ((9060101,9010104), (9070101,9070101)):
            a.truth = Random(payload).randbytes(240)
            other = bytearray(a.truth)
            other[116] ^= 12
            x, y = ns['render'](a.truth), ns['render'](other)
            for arm in ('aligned','advance','echo'):
                pcm = scale_channel(ns,855)(x, arm)
                # Reconstruct 911 stock without re-running native reception.
                left, right = (y,x) if payload == 9060101 and arm == 'echo' else (x,y)
                result = ns['run']('fit', feed=(pcm+left+right).tobytes()).stdout
                n, *parts = result.splitlines()
                delta = sum(float(s.split()[0])-float(s.split()[1]) for s in parts)
                check = score(np.asarray(pcm,dtype=float), np.asarray([left,right],dtype=float))
                assert np.isclose(delta,check,rtol=1e-8,atol=.01)
                print(payload, arm, int(n), round(delta))


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    run(Path(sys.argv[1]).resolve())
