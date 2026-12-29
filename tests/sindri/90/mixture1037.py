"""Free both path decisions for the 1036 column substitutions."""
from pathlib import Path
import sys

import numpy as np
from held1034 import contrast, metrics, observe, packed, rolling


def check(cache,folder,other):
    for seed in (9680101,9680102,10030101,10030102):
        pair = seed<10000000
        src,d,suffix = (other,other,'.cache') if pair else (cache,folder,'')
        for kind in (['0'] if pair else ['noise','intact']):
            key = f'{seed}-{kind}'
            stock,half = metrics(src,d,key,suffix,True)
            truth = (src/(key+suffix)).read_bytes()[:240]
            full = rolling(half)
            rival = rolling(np.delete(half,0,axis=1)) if pair else None
            def errors(x):
                return sum((u^v).bit_count() for u,v in zip(packed(x),truth,strict=True))
            assert not errors(full)
            for mask in ((0,1,2,4,8,15,14,13,11,7) if pair else (0,4,8,15)):
                mixed = stock.copy()
                for j in range(4):
                    if mask&(1<<j):
                        mixed[:,j] = half[:,j]
                soft = np.clip(mixed.sum(1),-127,127)
                early,end,_ = observe(soft.tolist(),1920)
                gap = contrast(rival,full,soft) if pair else None
                print(key,mask,gap,errors(early),errors(end),flush=True)
                if mask==0:
                    assert errors(early)=={'9680101-0':29,'10030101-noise':25,
                                           '10030102-noise':14}.get(key,0)
                if mask==15:
                    assert early==full


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    check(*map(Path,sys.argv[1:]))
