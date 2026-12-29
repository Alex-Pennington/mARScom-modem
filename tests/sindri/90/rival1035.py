"""Cross-score the union of half-feedback rolling paths on each repeat."""
from pathlib import Path
import sys

import numpy as np
from held1034 import metrics, rolling, contrast


def check(folder):
    for seed in (9680101,9680102):
        key = f'{seed}-0'
        stock,half = metrics(folder,folder,key,'.cache',True)
        paths = [rolling(half)]+[rolling(np.delete(half,i,axis=1)) for i in range(4)]
        unique = list(dict.fromkeys(map(tuple,paths)))
        print(seed,'full, omit 0..3', [unique.index(tuple(p)) for p in paths])
        truth = (folder/(key+'.cache')).read_bytes()[:240]
        for i,path in enumerate(unique):
            bad = [j for j in range(1920) if path[j]!=((truth[j//8]>>(j%8))&1)]
            print('path',i,'errors',bad)
            for label,rows in [('stock',stock),('half',half)]:
                gaps = [contrast(path,unique[0],v) for v in rows.T]
                assert sum(gaps)==contrast(path,unique[0],rows.sum(1))
                clipped = contrast(path,unique[0],np.clip(rows.sum(1),-127,127))
                print(label,gaps,sum(gaps),clipped)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    check(Path(sys.argv[1]))
