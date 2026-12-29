"""Challenge update patterns using disjoint payload/noise pairs and crossed controls."""
from collections import Counter
from pathlib import Path
from random import Random
import sys
from tempfile import TemporaryDirectory

from cross885 import A, aligned
from distance899 import build, instrument, local, observer


def run(bundle, exe):
    counts = Counter()
    with local(bundle) as (a, ns):
        observe = observer(ns, exe)
        for seed in range(9000101, 9000105):
            for label, payload, noise in [('fresh',seed,seed), ('old-data',A,seed),
                                          ('old-noise',seed,A)]:
                a.seed = noise
                a.truth = Random(payload).randbytes(240)
                x = ns['render'](a.truth)
                for sigma in (855,810):
                    obs, trace = observe(a, aligned(ns, x, noise, sigma))
                    _, _, signed, clean, bad, _, flipped = obs
                    flags = ''.join(str(trace[j][-1]) for j in (186,196))
                    status = 'excluded' if not clean else 'wrong' if bad else 'exact'
                    counts[label,flags,status] += 1
                    print(seed,label,sigma,flags,status,bad,round(signed,4),flipped,flush=True)
    print(counts)
    assert counts.total() == 24


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    with TemporaryDirectory() as tmp:
        run(Path(sys.argv[1]).resolve(), build(Path(tmp), Path(sys.argv[2]).resolve(), instrument))
