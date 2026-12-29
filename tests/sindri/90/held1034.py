"""Score two three-repeat rolling decisions on their omitted stock column."""
from pathlib import Path
import sys

import numpy as np
from locate1032 import metrics
from quarter957 import observe, packed
from feedback1023 import encode


def rolling(rows):
    return observe(np.clip(rows.sum(1),-127,127).tolist(),1920)[0]


def contrast(left,right,held):
    a,b = [np.fromiter(encode(x),dtype=np.int64) for x in (left,right)]
    margin = int(2*((a-b)@held[:3840]))
    assert margin==sum(2*(i-j)*int(v) for i,j,v in zip(a,b,held[:3840],strict=True))
    return margin


def check(cache,folder,other):
    for seed in (10030101,10030102,9680101,9680102):
        key = f'{seed}-noise' if seed>10000000 else f'{seed}-0'
        src,d,suffix = (cache,folder,'') if seed>10000000 else (other,other,'.cache')
        stock,half = metrics(src,d,key,suffix,True)
        pairs = []
        for j in range(4):
            left,right = [rolling(np.delete(r,j,axis=1)) for r in (stock,half)]
            pairs.append((left,right,contrast(left,right,stock[:,j])))
        truth = (src/(key+suffix)).read_bytes()[:240]
        def errors(x):
            return sum((u^v).bit_count() for u,v in zip(packed(x),truth,strict=True))
        assert errors(rolling(stock))=={10030101:25,10030102:14,9680101:29,9680102:0}[seed]
        print(seed,[(errors(l),errors(r),l==r,m) for l,r,m in pairs],flush=True)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    check(*map(Path,sys.argv[1:]))
