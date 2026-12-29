"""Matched noise removals and add-backs. Uses TX truth only for diagnosis."""
from pathlib import Path
from random import Random
import sys

from context879 import flip
from cross885 import A, B, aligned, measure
from noise774 import local


def signals(a, ns, seed):
    a.seed = seed
    a.truth = Random(seed).randbytes(240)
    x = ns['render'](a.truth)
    z = ns['render'](flip(a.truth, 1252))
    assert len(x) == len(z)
    power = [(i-j)**2 for i, j in zip(x, z)]
    center = max(range(len(x)), key=power.__getitem__)
    assert sum(power) and 1200 <= center <= len(x)-1200
    print(seed, center, 'TX energy share', sum(power[center-240:center+240])/sum(power))
    return x, aligned(ns, x, seed, 855), center


def run(bundle):
    with local(bundle) as (a, ns):
        for seed in (A, B):
            x, y, center = signals(a, ns, seed)
            for shift in (-960, 0, 960):
                window = slice(center+shift-240, center+shift+240)
                remove, retain = y[:], x[:]
                remove[window], retain[window] = x[window], y[window]
                for name, pcm in [('remove', remove), ('retain', retain)]:
                    print(shift, name, end=' ')
                    measure(ns, pcm)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    run(Path(sys.argv[1]).resolve())
