"""Locate necessary weight boundaries on new errors without fitting a receiver."""
from pathlib import Path
import sys

import numpy as np

from block1001 import closest, encode, scan
from fresh1003 import records, WEIGHTS
from span1000 import enumerate_masks
from thirds999 import design


def run(cache):
    _, code = enumerate_masks()
    remaining = [(a,b) for a in range(633,649) for b in range(670,695)]
    for key, truth, v, rows in records(cache):
        coded = np.array(list(encode(truth)))
        rel = 2*(1-2*coded[:,None])*rows[:3840]
        data = truth, rows[:3840], code @ rel[1264:1308], rel
        minimal = scan(data)
        if key.endswith('intact'):
            assert not minimal
        starts = (630,634,692,720)
        x = 2*(1-2*coded[:,None])*design(rows[:3840],starts)
        hits = []
        for end,(lo,proof) in minimal.items():
            remaining = [(a,b) for a,b in remaining if lo < a < end or lo < b < end]
            if not hits or hits[-1] <= lo:
                hits.append(end-1)
            gap, _ = closest(x,lo,end,WEIGHTS)
            crossed = [s for s in starts if lo < s < end]
            if not crossed:
                assert gap <= 0
            print(key,lo,end-1,proof[1],crossed,gap)
        for lo,end in zip(starts,starts[1:]):
            if end-lo > 6:
                print(key,'segment',lo,end-1,closest(x,lo,end,WEIGHTS)[0])
        print(key,'boundaries',hits,flush=True)
    print('shared', remaining)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    run(Path(sys.argv[1]))
