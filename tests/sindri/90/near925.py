"""Measure only the four nearest rivals absent from the 917 comparison."""
from pathlib import Path
from random import Random
import sys

import numpy as np

from cross885 import aligned
from noise774 import local
from taps767 import score


def run(bundle):
    with local(bundle) as (a,ns):
        for a.seed,sites in ((9150101,[(102,52,60),(186,16,17),(552,16,17)]),
                             (9150102,[(150,16,17)])):
            a.truth = Random(a.seed).randbytes(240)
            left = ns['render'](a.truth)
            pcm = aligned(ns,left,a.seed,855)
            for j,winner,other in sites:
                mask = winner^other
                assert mask in (8,1)
                bit = j+6-mask.bit_length()
                right = bytearray(a.truth)
                right[bit//8] ^= 1<<(bit%8)
                wave = ns['render'](right)
                n,*parts = ns['run']('fit',feed=(pcm+left+wave).tobytes()).stdout.splitlines()
                delta = sum(float(s.split()[0])-float(s.split()[1]) for s in parts)
                check = score(np.asarray(pcm,dtype=float), np.asarray([left,wave],dtype=float))
                assert np.isclose(delta,check,rtol=1e-8,atol=.01)
                print(a.seed,j,bit,int(n),round(delta))


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    run(Path(sys.argv[1]).resolve())
