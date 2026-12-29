"""Frozen gap diagnostic using only decoder inputs and released decisions."""
from collections import Counter
import sys

from cost817 import forced
from check802 import replay, require, read
from check689 import EDGES
from fresh803 import FRESH
from taps810 import CASES


def gaps(u,old):
    # The backward cost accounts for exactly 34 future inputs after each choice.
    prefix = [0]+[10**9]*63
    for i in range(720):
        a,b = u[2*i:2*i+2]
        if i>=624:
            suffix = [0]*64
            for t in range(i+34,i,-1):
                p,q = u[2*t:2*t+2]
                value = [10**9]*64
                for s,d,x,y,_ in EDGES:
                    cost = x*p+y*q+suffix[d]
                    if cost<value[s]:
                        value[s] = cost
                suffix = value
            opt = [10**9]*2
            for s,d,x,y,k in EDGES:
                cost = prefix[s]+x*a+y*b+suffix[d]
                if cost<opt[k]:
                    opt[k] = cost
            gap = opt[1-old[i]]-opt[old[i]]
            require(gap>=0,'decision')
            yield gap,i
        nxt = [10**9]*64
        for s,d,x,y,_ in EDGES:
            cost = prefix[s]+x*a+y*b
            if cost<nxt[d]:
                nxt[d] = cost
        prefix = nxt


def check(first,second):
    seen,truths = set(),{}
    stats = Counter()
    for path,roster in [(first,FRESH),(second,CASES)]:
        for r,key in zip(read(path),roster,strict=True):
            require((r['task'],r['seed'])==key and r['pcm'] not in seen,'identity')
            seen.add(r['pcm'])
            b = r['blocks'][7]
            d = b['snapshot']
            replay(d)
            require(truths.setdefault(r['seed'],d['truth'])==d['truth'],'pair')
            u,old = d['soft'],d['emitted']
            values = list(gaps(u,old))
            gap,i = min(values)
            require(len(values)==96 and forced(u,i,1-old[i])[0]-forced(u,i,old[i])[0]==gap,
                    'forward check')
            flag = gap<=2
            wrong = [k for k in range(624,720) if old[k]!=d['truth'][k]]
            require(wrong==b['bits'] and b['before_finish'] and b['passed']
                    and r['stream']['ok'] and r['stream']['sequence']==1
                    and len(wrong)==r['stream']['overlap_bit_errors'],'stock release')
            stats[bool(wrong),flag] += 1
            print(r['seed'],r['task'].split('-')[-1],len(wrong),gap,i,
                  sum(x<=2 for x,_ in values))
    require(len(seen)==16 and len({tuple(t) for t in truths.values()})==8,'coverage')
    print(dict(stats),'fail' if stats[True,False] or stats[False,True] else 'pass')


if __name__=='__main__':
    check(*sys.argv[1:])
