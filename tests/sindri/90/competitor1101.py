# SPDX-License-Identifier: GPL-3.0-or-later
"""Check identity and uniqueness of the forced wrong competitor at 695."""
from extensions1100 import Path,sys,inputs,RIVAL,path_cost,forced
from prefix1099 import winners,differences
from commit1075 import EDGES


def constrained(v,i,bit):
    # Store one representative and the total multiplicity of each best cost.
    live = {0:(0,1,0)}
    for j,(u,w) in enumerate(zip(v[::2],v[1::2],strict=True)):
        nxt = {}
        for s,b,t,x,y in EDGES:
            if s not in live or (i==j and b!=bit):
                continue
            cost,n,p = live[s]
            cost += 2*(x*u+y*w)
            if t not in nxt or cost<nxt[t][0]:
                nxt[t] = cost,n,p|(b<<j)
            elif cost==nxt[t][0]:
                nxt[t] = cost,n+nxt[t][1],nxt[t][2]
        live = nxt
    low = min(c for c,n,p in live.values())
    return low,sum(n for c,n,p in live.values() if c==low),min(p for c,n,p in live.values() if c==low)


def split(v,a,b):
    edges = {(s,d):(t,x,y) for s,d,t,x,y in EDGES}
    s = t = 0
    delta = []
    for j,(u,w) in enumerate(zip(v[::2],v[1::2],strict=True)):
        s,x,y = edges[s,(a>>j)&1]
        t,h,k = edges[t,(b>>j)&1]
        for index,d in ((2*j,2*u*(x-h)),(2*j+1,2*w*(y-k))):
            if d:
                delta.append((index,d))
    assert sum(d for _,d in delta)==path_cost(v,a,j)-path_cost(v,b,j)
    return delta


def report(folder):
    mask = None
    for seed,site,values,truth in inputs(folder):
        v = values[:1392]
        if mask is None:
            assert seed==9680101 and site is None
            mask = (winners(v)[-1]^truth)&((1<<696)-1)
            print('competitor',differences(mask,0,696))
        candidate = truth^mask
        for i in (649,660):
            bit = 1-((truth>>i)&1)
            assert (candidate>>i)&1==bit
            low,n,path = constrained(v,i,bit)
            assert low==list(forced(v,i))[-1][bit]==path_cost(v,path,695)
            print(seed,site,i,'count',n,'excess',path_cost(v,candidate,695)-low,
                  'different',len(differences(path,candidate,696)))
        if seed==9680101:
            rival = ((truth^sum(1<<j for j in RIVAL))&((1<<695)-1))|(1<<695)
            print('branch differences',split(v,rival,candidate),flush=True)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    report(Path(sys.argv[1]))
