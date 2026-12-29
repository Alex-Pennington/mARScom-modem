"""Transfer the aligned 885 challenge to the three other pinned channel arms."""
from pathlib import Path
from random import Random
import sys

from cross885 import A, aligned, measure
from noise774 import local


def scale_channel(ns, sigma):
    source = Path(ns['__file__']).read_text().split('def channel(', 1)[1]
    body = 'def channel(' + source.split('def compare(', 1)[0]
    assert body.count('broad.gauss(0,900)') == 1 and sigma in (810, 855)
    scope = ns.copy()
    exec(body.replace('broad.gauss(0,900)', f'broad.gauss(0,{sigma})'), scope)
    return scope['channel']


def run(bundle):
    with local(bundle) as (a, ns):
        for a.seed in (A, 8860101):
            a.truth = Random(a.seed).randbytes(240)
            x = ns['render'](a.truth)
            if a.seed != A:
                print(a.seed, 'intact', end=' ')
                row, after = measure(ns, x)
                assert row['clean'] and not row['errors'] and not after
            for sigma in (855, 810):
                channel = scale_channel(ns, sigma)
                assert channel(x, 'aligned') == aligned(ns, x, a.seed, sigma)
                for arm in ('advance', 'delay', 'echo'):
                    print(a.seed, sigma, arm, end=' ')
                    measure(ns, channel(x, arm))


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    run(Path(sys.argv[1]).resolve())
