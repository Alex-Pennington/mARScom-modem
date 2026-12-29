"""Re-encode free rolling and terminal payloads against the full half path."""
from pathlib import Path
import sys

import numpy as np
from held1034 import contrast, encode, metrics, observe, packed, rolling


def compare(path,ref,soft):
    assert len(path)==len(ref)==1920
    changed = np.flatnonzero(np.array(path)!=ref)
    if not changed.size:
        assert contrast(path,ref,soft)==0
        return 0,None,None,0
    # A common six-bit suffix gives identical encoder state at payload end.
    if changed[-1]>=len(ref)-6:
        raise ValueError('open boundary')
    x,y = [np.fromiter(encode(p),dtype=np.int64) for p in (path,ref)]
    ix = np.flatnonzero(x!=y)
    assert ix[0]>=2*changed[0] and ix[-1]<2*(changed[-1]+7)
    gap = contrast(path,ref,soft)
    assert gap==2*sum(int(soft[i])*(int(x[i])-int(y[i])) for i in ix)
    return len(changed),int(changed[0]),int(changed[-1]),gap


def check(folder):
    for seed in (9680101,9680102):
        key = f'{seed}-0'
        stock,half = metrics(folder,folder,key,'.cache',True)
        ref = rolling(half)
        rival = rolling(np.delete(half,0,axis=1))
        assert packed(ref)==(folder/(key+'.cache')).read_bytes()[:240]
        for mask in (4,8,7,15):
            rows = np.where([(mask>>i)&1 for i in range(4)],half,stock)
            soft = np.clip(rows.sum(1),-127,127)
            early,end,_ = observe(soft.tolist(),1920)
            fixed = contrast(rival,ref,soft)
            a,b = [compare(x,ref,soft) for x in (early,end)]
            assert a[3]-b[3]==contrast(early,end,soft)
            print(seed,mask,fixed,a,b)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    check(Path(sys.argv[1]))
