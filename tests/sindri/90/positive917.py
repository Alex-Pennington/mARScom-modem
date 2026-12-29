"""Challenge every exact ++ tie from 915 with a two-bit waveform comparison."""
from pathlib import Path
from random import Random
import sys

import numpy as np

from cross885 import aligned
from noise774 import local
from taps767 import score


def run(bundle):
    with local(bundle) as (a, ns):
        for a.seed in (9150101,9150102):
            a.truth = Random(a.seed).randbytes(240)
            left = ns['render'](a.truth)
            pcm = aligned(ns, left, a.seed, 855)
            # 915 retained counts only. Reconstruct soft values to identify locations.
            raw, soft, clean, _ = ns['observe'](pcm,1920)
            assert clean and raw == a.truth
            sites = [j for j in range(0,1920,6) if 0 < soft[j] == soft[j+1] < 50]
            assert len(sites) == 3
            for j in sites:
                other = bytearray(raw)
                for bit in (j,j+1):
                    other[bit//8] ^= 1 << (bit%8)
                right = ns['render'](other)
                n, *parts = ns['run']('fit',feed=(pcm+left+right).tobytes()).stdout.splitlines()
                delta = sum(float(s.split()[0])-float(s.split()[1]) for s in parts)
                check = score(np.asarray(pcm,dtype=float), np.asarray([left,right],dtype=float))
                assert np.isclose(delta,check,rtol=1e-8,atol=.01)
                print(a.seed,j,soft[j],int(n),round(delta))


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    run(Path(sys.argv[1]).resolve())
