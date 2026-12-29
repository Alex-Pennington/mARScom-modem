"""Track possible bits across all minimum-cost prefixes of every state."""
from pathlib import Path
import sys

import numpy as np
from support929 import EDGES
from whole1041 import cases
from stable1040 import winners


def step(paths,j,u,v):
    # cost, deterministic representative, bitwise intersection, bitwise union
    nxt = {}
    for s,b,t,x,y in EDGES:
        if s not in paths:
            continue
        cost,word,lo,hi = paths[s]
        d = cost+2*(x*u+y*v)
        bit = b<<j
        if t not in nxt or d<nxt[t][0]:
            nxt[t] = d,word|bit,lo|bit,hi|bit
        elif d==nxt[t][0]:
            _,first,left,right = nxt[t]
            nxt[t] = d,first,left&(lo|bit),right|hi|bit
    return nxt


def measure(v,n,lags=(34,68)):
    assert len(v)>=2*(n+max(lags))
    paths = {0:(0,0,0,0)}
    out = {lag:np.zeros((n,3),dtype=int) for lag in lags}
    for j in range(n+max(lags)):
        paths = step(paths,j,v[2*j],v[2*j+1])
        if j<min(lags):
            continue
        assert len(paths)==64
        best = paths[min(paths,key=lambda t:(paths[t][0],t))][1]
        one,many = 0,0
        for _,word,lo,hi in paths.values():
            one |= best^word
            many |= lo^hi
        for lag in lags:
            i = j-lag
            if 0<=i<n:
                out[lag][i] = (best>>i)&1,(one>>i)&1,((one|many)>>i)&1
    return out


def check(first,second):
    for seed,i,truth,v,early,end in cases(first,second):
        h = winners(v)
        row = []
        for lag,result in measure(v,len(truth)).items():
            best,one,many = result.T
            np.testing.assert_array_equal(best,[(h[j+lag]>>j)&1 for j in range(len(truth))])
            assert (one<=many).all()
            if lag==34:
                np.testing.assert_array_equal(best,early)
            wrong = best!=truth
            assert not np.any((many==0)&(best!=end))
            row.append(tuple(map(int,(wrong.sum(),one.sum(),many.sum(),sum(wrong&(many==0))))))
        print(seed,i,*row)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    check(*map(Path,sys.argv[1:]))
