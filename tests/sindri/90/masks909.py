"""Compare individual QR masks with the shared 907 grid, without selecting."""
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
            x = ns['render'](a.truth)
            arms = [('delay', scale_channel(ns,855)(x,'delay'))]
            if payload == 9060101:
                arms.append(('intact', x))
            for arm, pcm in arms:
                # Stock from 907. Do not decode again to measure a different mask.
                stock = bytearray(a.truth)
                if payload == 9060101 and arm == 'delay':
                    stock[116] ^= 12
                left = ns['render'](stock)
                for mask in (1,2,3):
                    other = stock[:]
                    other[116] ^= mask << 2
                    right = ns['render'](other)
                    output = ns['run']('fit', feed=(pcm+left+right).tobytes()).stdout
                    n, *segments = output.splitlines()
                    delta = sum(float(v.split()[0])-float(v.split()[1]) for v in segments)
                    check = score(np.asarray(pcm,dtype=float), np.asarray([left,right],dtype=float))
                    assert np.isclose(delta,check,rtol=1e-8,atol=.01)
                    print(payload, arm, mask, int(n), round(delta), flush=True)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    run(Path(sys.argv[1]).resolve())
