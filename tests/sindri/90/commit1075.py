# SPDX-License-Identifier: GPL-3.0-or-later
"""Compare forced prefix costs at release and after all future steps."""
from rival1074 import sys,Path,np,observe,scale,pinned,donors
from penalty1043 import direct,EDGES


def forced(v,i):
    # Keep both constrained problems separate even after states merge.
    costs = [{0:0},{0:0}]
    for j,(u,w) in enumerate(zip(v[::2],v[1::2],strict=True)):
        for h,prev in enumerate(costs):
            nxt = {}
            for s,b,t,x,y in EDGES:
                if s not in prev or (i==j and b!=h):
                    continue
                value = prev[s]+2*(x*u+y*w)
                if t not in nxt or value<nxt[t]:
                    nxt[t] = value
            costs[h] = nxt
        if j>=i:
            yield tuple(min(c.values()) for c in costs)


def check(rows,i=637):
    v = np.clip(rows.sum(1),-127,127).tolist()
    em,end,_ = observe(v,1920)
    a,b = em[i],end[i]
    history = list(forced(v,i))
    for h in (0,1):
        assert min(direct(v,i,h,34))==history[34][h]
    gap = [x[1-b]-x[b] for x in history]
    assert gap[-1]>=0 and history[34][a]==min(history[34])
    stable = max((j for j,g in enumerate(gap) if g<=0),default=-1)+1
    assert stable<len(gap)
    return a,b,gap[34],i+stable,gap[stable],gap[-1],gap[32:40]


def report(folder):
    data = pinned(folder,'10500102-0')
    for n in (5,6):
        for name,_,rows in donors(scale(data,n)):
            if name in ('01','03'):
                print(n,name,check(rows),flush=True)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    report(Path(sys.argv[1]))
