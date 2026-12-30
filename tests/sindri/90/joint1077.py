# SPDX-License-Identifier: GPL-3.0-or-later
"""Four constrained path costs for two consecutive bits, in time order."""
from commit1075 import np,Path,sys,pinned,scale,donors,EDGES,forced,observe
from settle1039 import winners


def joint(v,i):
    paths = {(0,''):0}
    for j,(u,w) in enumerate(zip(v[::2],v[1::2],strict=True)):
        nxt = {}
        for (s,label),cost in paths.items():
            for b in range(2):
                src,bit,t,x,y = EDGES[2*s+b]
                assert (src,bit)==(s,b)
                key = t,label+str(b) if j in (i,i+1) else label
                value = cost+2*(x*u+y*w)
                if key not in nxt or value<nxt[key]:
                    nxt[key] = value
        paths = nxt
        if j>i:
            best = {}
            for (_,label),value in paths.items():
                if label not in best or value<best[label]:
                    best[label] = value
            yield best


def check(rows,i=636):
    v = np.clip(rows.sum(1),-127,127).tolist()
    h = winners(v)
    rolling,end,_ = observe(v,1920)
    def pair(j,k):
        return str(h[j]>>i&1)+str(h[k]>>(i+1)&1)
    late = pair(-1,-1)
    assert late==''.join(map(str,end[i:i+2]))
    a,b = [pair(i+lag,i+lag+1) for lag in (34,35)]
    assert a==''.join(map(str,rolling[i:i+2]))
    levels = list(joint(v,i))
    for k in (0,1):
        for d,c in zip(levels,list(forced(v,i+k))[1-k:],strict=True):
            assert c==tuple(min(x for label,x in d.items() if label[k]==bit)
                            for bit in '01')
    print('34/35/end',a,b,late)
    for j in (670,671,672,len(h)-1):
        costs = levels[j-i-1]
        low = min(costs.values())
        assert costs[pair(j,j)]==low
        print(j,pair(j,j),[costs[s]-low for s in sorted(costs)],flush=True)


def report(folder):
    data = pinned(folder,'10500102-0')
    for n in (5,6,8):
        for name,_,rows in donors(scale(data,n)):
            if name in ('01','03'):
                print(n,name)
                check(rows)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    report(Path(sys.argv[1]))
