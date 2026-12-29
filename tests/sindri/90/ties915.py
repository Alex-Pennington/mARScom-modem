"""Count same-symbol 0/1 magnitude ties on two disjoint aligned controls."""
from collections import Counter
from pathlib import Path
from random import Random
import sys

from cross885 import aligned
from noise774 import local


def sign(v):
    return '+' if v > 0 else '-' if v < 0 else '0'


def run(bundle):
    with local(bundle) as (a, ns):
        for a.seed in (9150101,9150102):
            a.truth = Random(a.seed).randbytes(240)
            pcm = aligned(ns, ns['render'](a.truth), a.seed, 855)
            raw, soft, clean, variant = ns['observe'](pcm,1920)
            row = ns['compare'](pcm,raw,soft,clean,variant)
            bad = set(row['errors'])
            assert len(soft) == 1920 and clean
            minimum = min(map(abs,soft))
            counts = Counter()
            excluded = unequal = 0
            for i in range(0,1920,6):
                u, v = soft[i:i+2]
                if max(abs(u),abs(v)) >= 50:
                    excluded += 1
                elif abs(u) != abs(v):
                    unequal += 1
                else:
                    counts[sign(u)+sign(v), int(i in bad)+int(i+1 in bad), abs(u)==minimum] += 1
            assert excluded+unequal+counts.total() == 320
            print(a.seed, sorted(bad), row['test'], row['selected']==row['whole'],
                  minimum, excluded, unequal, sorted(counts.items()))


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    run(Path(sys.argv[1]).resolve())
