"""Measure least cost of forcing a bit away from unanimous survivor choices."""
from pathlib import Path
import sys

import numpy as np
from consensus1042 import EDGES, cases, measure

INF = 10**8


def gaps(v,decisions,lag):
    n = len(decisions)
    # Two incoming edges per state in destination order.
    edges = np.array(sorted(EDGES,key=lambda e:e[2])).reshape(64,2,5)
    source,_,_,x,y = edges.transpose(2,0,1)
    u,w = np.array(v[:2*(n+lag)],dtype=np.int64).reshape(-1,2).T
    cost = 2*(u[:,None,None]*x+w[:,None,None]*y)
    best = np.full((n+lag,64),INF,dtype=np.int64)
    prev = np.full(64,INF,dtype=np.int64)
    prev[0] = 0
    for j,c in enumerate(cost):
        best[j] = (prev[source]+c).min(axis=1)
        prev = best[j]
    # Newest bit is the high bit of the destination state.
    forced = best[:n].copy()
    forced[(np.arange(64)>>5)==np.asarray(decisions)[:,None]] = INF
    for k in range(1,lag+1):
        c = cost[k:n+k]
        forced = np.minimum(forced[:,source[:,0]]+c[:,:,0],forced[:,source[:,1]]+c[:,:,1])
    return forced-best[lag:]


def direct(v,i,bit,lag):
    prev = {0:0}
    for j in range(i+lag+1):
        u,w = v[2*j:2*j+2]
        nxt = {}
        for s,b,t,x,y in EDGES:
            if s in prev and (j!=i or bit is None or bit==b):
                d = prev[s]+2*(x*u+y*w)
                nxt[t] = min(nxt.get(t,INF),d)
        prev = nxt
    return np.array([prev[j] for j in range(64)])


def check(first,second):
    for seed,i,truth,v,early,end in cases(first,second):
        best,_,disputed = measure(v,len(truth),(68,))[68].T
        if disputed.any():
            continue
        g = gaps(v,best,68)
        assert g.min()>0
        j = int(g.min(1).argmin())
        np.testing.assert_array_equal(g[j],direct(v,j,1-best[j],68)-direct(v,j,None,68))
        print(seed,i,int(sum(best!=truth)),int(g.min()),j,int(g[j].argmin()),flush=True)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    check(*map(Path,sys.argv[1:]))
