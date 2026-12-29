"""Truth rank among all length-90 paths between two fixed encoder states."""
from itertools import islice
from collections import Counter
import sys

from check683 import branches, require, read
from check685 import load, orient
from check802 import signed, A, B
from repeats685 import WRONG, EXACT
from fresh803 import FRESH


def histogram(u):
    # Lower bound is the minimum cost to return from state s to 0.
    require(len(u)==180 and all(type(x)==int and abs(x)<=127 for x in u),'vector')
    inf = 1000000
    bound = [[inf]*64 for _ in range(91)]
    bound[90][0] = 0
    def edges(j,s):
        for bit in (0,1):
            dst,a,b = branches(s,bit)
            yield dst, a*u[2*j]+b*u[2*j+1]
    for j in reversed(range(90)):
        for s in range(64):
            bound[j][s] = min(c+bound[j+1][dst] for dst,c in edges(j,s))
    live = {0:Counter({0:1})}
    for j in range(90):
        nxt = {}
        for s,h in live.items():
            for dst,c in edges(j,s):
                cut = -bound[j+1][dst]-c
                out = nxt.setdefault(dst,Counter())
                for cost,n in h.items():
                    if cost<=cut:
                        out[cost+c] += n
        live = {s:h for s,h in nxt.items() if h}
    require(set(live)=={0} and min(live[0])==bound[0][0] and max(live[0])==0,'bound')
    return live[0]


def top(u,k=8):
    # Other state ordering, direct convolution masks, no bound pruning.
    paths = {0:[0]}
    for j in range(90):
        nxt = {}
        for s,scores in paths.items():
            for bit in (0,1):
                shift = (s<<1)+bit
                add = sum(u[2*j+i]*(sum(shift>>t&1 for t in taps)%2)
                          for i,taps in enumerate((A,B)))
                nxt.setdefault(shift&63,[]).extend(c+add for c in scores)
        paths = {s:sorted(v)[:k] for s,v in nxt.items()}
    return paths[0]


def vectors(old,new):
    for r,_ in load(old):
        if (r['task'],r['seed']) in WRONG+EXACT:
            b = r['blocks'][7]
            yield r,orient(b['signed'][:180],set(b['bits']))
    for r,key in zip(read(new),FRESH,strict=True):
        require(key==(r['task'],r['seed']),'fresh')
        d = r['blocks'][7]['snapshot']
        yield r,signed(d['soft'],d['truth'])[1260:1440]


def check(old,new):
    for r,u in vectors(old,new):
        h = histogram(u)
        best = top(u)
        require(list(islice((c for c in sorted(h) for _ in range(h[c])),8))==[x for x in best if x<=0],'list')
        print(r['seed'],r['task'].split('-')[-1],min(h),h.total()-h[0],h[0]-1,best[-1])


if __name__=='__main__':
    check(*sys.argv[1:])
