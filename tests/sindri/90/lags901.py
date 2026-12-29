"""Test whether the two selected update lags uniquely mark a wrong payload bit."""
from collections import Counter
from pathlib import Path
from random import Random
import sys
from tempfile import TemporaryDirectory

from cross885 import aligned
from distance899 import build, instrument, local, observer


def run(bundle, exe):
    totals = Counter()
    examples = {}
    with local(bundle) as (a, ns):
        observe = observer(ns, exe)
        for a.seed in range(9010101,9010105):
            a.truth = Random(a.seed).randbytes(240)
            x = ns['render'](a.truth)
            for sigma in (855,810):
                obs, trace = observe(a, aligned(ns, x, a.seed, sigma))
                _, _, _, clean, bad, _, _ = obs
                counts = Counter()
                for i in range(22,209):
                    flags = ''.join(str(trace[i-k][2]) for k in (22,12))
                    wrong = 6*i+4 in bad
                    key = 'excluded' if not clean else 'wrong' if wrong else 'correct'
                    counts[flags,key] += 1
                    if clean and not bad:
                        examples.setdefault(flags, (a.seed,sigma,i))
                assert counts.total() == 187
                print(a.seed,sigma,clean,bad,counts)
                totals.update(counts)
    assert totals.total() == 1496
    print(totals,examples)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    with TemporaryDirectory() as tmp:
        run(Path(sys.argv[1]).resolve(), build(Path(tmp), Path(sys.argv[2]).resolve(), instrument))
