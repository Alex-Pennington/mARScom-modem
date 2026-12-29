"""Measure repeat and single-site sensitivity with 1035 paths fixed."""
from pathlib import Path
import sys

import numpy as np
from held1034 import contrast, encode, metrics, rolling


def contributions(left,right,rows):
    x,y = [np.fromiter(encode(p),dtype=np.int64) for p in (left,right)]
    summed = rows.sum(axis=1,dtype=np.int64)
    values = np.stack([summed,np.clip(summed,-127,127)])
    terms = 2*(x-y)*values[:,:len(x)]
    for v,t in zip(values,terms):
        assert t.sum()==contrast(left,right,v)
    return terms[:,x!=y]


def bounds(t):
    total = t.sum(axis=1)
    if not t.shape[1]:
        return np.stack([total,total,total],axis=1)
    remaining = total[:,None]-t
    return np.stack([total,remaining.min(1),remaining.max(1)],axis=1)


def check(folder):
    for seed in (9680101,9680102):
        stock,half = metrics(folder,folder,f'{seed}-0','.cache',True)
        reference = rolling(half)
        for omit in (0,1):
            rival = rolling(np.delete(half,omit,axis=1))
            for mask in (0,1,2,4,8,15,14,13,11,7):
                rows = np.where([(mask>>i)&1 for i in range(4)],half,stock)
                t = contributions(rival,reference,rows)
                b = bounds(t)
                if seed==9680102:
                    assert not t.size and not b.any()
                else:
                    print(omit,mask,t.shape[1],b.tolist())
    print('exact control tied')


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    check(Path(sys.argv[1]))
