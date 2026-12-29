"""Count paths rejoining the true encoder state, with exact exterior bits."""
from collections import Counter
from itertools import product
from pathlib import Path
import sys

from block1001 import closest
from count941 import EDGES, encode, metric
from fresh1003 import records


def closed(values, fixed=()):
    # Relative costs for XOR paths starting and ending at zero.
    n = len(values)//2
    suffix = [[None]*64 for _ in range(n+1)]
    suffix[n][0] = 0
    for j in reversed(range(n)):
        a,b = values[2*j:2*j+2]
        for s,bit,t,x,y in EDGES:
            if bit and j in fixed:
                continue
            if suffix[j+1][t] is None:
                continue
            cost = a*x+b*y+suffix[j+1][t]
            if suffix[j][s] is None or cost < suffix[j][s]:
                suffix[j][s] = cost
    live = {0:Counter({0:1})}
    for j in range(n):
        a,b = values[2*j:2*j+2]
        nxt = {}
        for s,costs in live.items():
            for _,bit,t,x,y in EDGES[2*s:2*s+2]:
                if bit and j in fixed:
                    continue
                if suffix[j+1][t] is None:
                    continue
                add = a*x+b*y
                for cost,count in costs.items():
                    if cost+add+suffix[j+1][t] <= 0:
                        nxt.setdefault(t,Counter())[cost+add] += count
        live = nxt
    assert set(live) == {0} and min(live[0]) == suffix[0][0] and live[0][0] >= 1
    return live[0]


def check():
    for v in ([0]*32,list(range(-16,16)),[1,1,-1,0]*8):
        costs = [metric(list(bits)+[0]*6,v) for bits in product((0,1),repeat=10)]
        assert closed([2*x for x in v]) == Counter(c for c in costs if c <= 0)


def run(cache):
    check()
    for key,truth,v,_ in records(cache):
        rel = v[:3840].copy()
        rel *= [2*(1-2*b) for b in encode(truth)]
        for lo,end in [(630,720),(540,720),(630,810),(540,810)]:
            h = closed(rel[2*lo:2*end].tolist())
            best,_ = closest(rel[:,None],lo,end,[1])
            assert min(h) == min(best,0)
            print(key,lo,end,h.total()-h[0]+1,h.total(),best)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    run(Path(sys.argv[1]))
