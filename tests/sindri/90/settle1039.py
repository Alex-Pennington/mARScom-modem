"""Trace best-path reversals after rolling emission. No decoder changes."""
from pathlib import Path
import sys

import numpy as np
from support929 import EDGES, observe
from locate1032 import metrics


def winners(soft):
    paths = {0:(0,0)}
    history = []
    for j,(u,v) in enumerate(zip(soft[::2],soft[1::2],strict=True)):
        nxt = {}
        for s,b,t,x,y in EDGES:
            if s not in paths:
                continue
            cost,word = paths[s]
            value = cost+2*(x*u+y*v)
            if t not in nxt or value<nxt[t][0]:
                nxt[t] = value,word|(b<<j)
        paths = nxt
        best = min(paths,key=lambda s:(paths[s][0],s))
        history.append(paths[best][1])
    return history


def delays(history,n,lag):
    """Last disagreement plus one, indexed by bit. Zero means none since emission."""
    if len(history)<n+lag:
        raise ValueError('short trace')
    last = np.zeros(n,dtype=int)
    for j in range(lag,len(history)):
        mask = (1<<min(n,j-lag+1))-1
        delta = (history[j]^history[-1])&mask
        while delta:
            i = delta.bit_length()-1
            last[i] = j-i+1
            delta ^= 1<<i
    return last


def check(folder):
    n,lag = 1920,34
    for seed in (9680101,9680102):
        stock,half = metrics(folder,folder,f'{seed}-0','.cache',True)
        for mask in (4,8,7,15):
            rows = np.where([(mask>>i)&1 for i in range(4)],half,stock)
            soft = np.clip(rows.sum(1),-127,127).tolist()
            early,end,_ = observe(soft,n)
            h = winners(soft)
            assert early==[(h[i+lag]>>i)&1 for i in range(n)]
            assert end==[(h[-1]>>i)&1 for i in range(n)]
            changed = np.array(early)!=end
            stable = delays(h,n,lag)
            assert (stable[changed]>lag).all()
            def stats(a):
                return int(np.count_nonzero(a)),int(a.max(initial=0)),int(sum(a>2*lag))
            print(seed,mask,'different',stats(stable[changed]),'reversals',stats(stable[~changed]))


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    check(Path(sys.argv[1]))
