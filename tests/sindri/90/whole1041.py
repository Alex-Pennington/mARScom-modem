"""Measure whole-payload decision stability in archived timing controls."""
from pathlib import Path
from random import Random
import sys

import numpy as np
from quarter957 import BAD, packed, read
from stable1040 import classify, observe, winners


def cases(first,second):
    for seed in (*BAD,9680101,9680102):
        for i in range(0 if seed in BAD else 1,3):
            truth,v = read(first if seed in BAD else second,f'{seed}-{i}')
            assert packed(truth)==Random(seed).randbytes(240)
            early,end,_ = observe(v,1920)
            ix = np.flatnonzero(np.array(early)!=truth)
            if seed in BAD:
                assert ix.tolist()==sorted(BAD[seed][i])
            else:
                assert len(ix)==((30,8)[i-1] if seed==9680101 else 0)
            yield seed,i,truth,v,early,end


def check(first,second):
    for seed,i,truth,v,early,end in cases(first,second):
        h = winners(v)
        row = []
        for lag in (34,68):
            out,terminal,counts = classify(h,truth,lag)
            if lag==34:
                np.testing.assert_array_equal(out,early)
            np.testing.assert_array_equal(terminal,end)
            wrong,moving = sum(counts[:3]),sum(counts[1:])
            row.append((wrong,moving))
        print(seed,i,*row)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    check(*map(Path,sys.argv[1:]))
