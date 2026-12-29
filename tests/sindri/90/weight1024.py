"""Offline signed metrics only. Hold feedback history fixed for every projection."""
from pathlib import Path
import sys

import numpy as np
from feedback1023 import parse, encode
from fresh1003 import records, grade
from closed1013 import closest


def rival(cache):
    (_,truth,v,_), = [r for r in records(cache) if r[0]=='10030102-noise']
    signs = np.array([1-2*b for b in encode(truth)])
    cost,diff = closest((2*v[:3840]*signs)[:,None],678,720,[1])
    idx = np.flatnonzero(list(encode([int(i in diff) for i in range(1920)])))
    assert cost==-12 and len(idx)==18
    return idx


def run(cache,folder):
    idx = rival(cache)
    results = []
    for key,truth,v,rows in records(cache):
        lines = (folder/key).read_text().splitlines()
        _,order,signs,rot,scale,raw = parse(key,lines,truth,v,rows)
        metrics = []
        for weight in (1,.5,0):
            x = rot[:,2].real+weight*rot[:,3].real
            values = scale*x
            q = np.pad(np.clip(values,-127,127).astype(int),(0,rows.size-len(raw)))[order]
            summed = np.clip(q.sum(1),-127,127)
            if weight==1:
                assert np.array_equal(q,rows) and np.array_equal(summed,v)
            a,b = grade(truth,summed[:,None],[1])[1:]
            metrics.append([a,b])
            print(key,weight,a,b,'margin',2*sum(summed[idx]*signs[idx]),
                  'sites',summed[1416:1418]*signs[1416:1418],flush=True)
        results.append(metrics)
    x = np.array(results)
    for i in (1,2):
        diff = x[:,i]-x[:,0]
        print((1,.5,0)[i], 'reject' if (diff>0).any() or
              (diff[::2]!=0).any() or (diff[1::2].sum(0)>=0).any() else 'inspect')


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    run(*map(Path,sys.argv[1:]))
