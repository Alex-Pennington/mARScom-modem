"""Negative minimum ties at two neighboring release horizons, restricted to saved soft inputs."""
from itertools import chain
import sys

from agreement691 import direct, weight
from check690 import combine, decode, changes, inspect, rows, fresh, require
from check692 import rows as noisy


def optima(pairs):
    n = len(pairs)
    links = [None]*n
    for i,(p,x) in enumerate(pairs):
        q,y = pairs[i^2]
        links[p] = q,weight(x,y)
    best = 0
    hits = []
    for lo in range(n):
        total = 0
        for j in range(lo,min(n,lo+720)):
            k,c = links[j]
            total += -c if lo<=k<j else c
            if total<best:
                best,hits = total,[(lo,j+1)]
            elif total==best and best<0:
                hits.append((lo,j+1))
    # The frozen selector takes the empty interval on zero cost.
    if not hits:
        hits = [(0,0)]
    require(all(direct(pairs,a,z)==best for a,z in hits),'crossing sum')
    return best,hits


def evaluate(r):
    u,native,ref,pairs = inspect(r)
    b = r['blocks'][2]
    require(b['before_finish'] and b['decided']==686 and b['end']==67,'release')
    for length in (720,1440):
        ps = pairs[:length]
        target = ref[:506+length//4]
        original = native[:len(target)]
        require(decode(u[:1080+length//2])==original,'decision prefix')
        base = changes(original,target)
        best,hits = optima(ps)
        shortest = min(hits,key=lambda x:(x[1]-x[0],x))
        outcomes = {}
        for lo,hi in hits:
            out = decode(u[:1080]+combine(ps,lo,hi)) if hi-lo>=90 else original
            err = changes(out,target)
            outcomes[lo,hi] = (len(err),len(err-base),sum(i<536 for i in err-base))
        yield (best,len(hits),len(base),hits[0],outcomes[hits[0]],shortest,
               outcomes[shortest],min(outcomes.values()),max(outcomes.values()))


if __name__=='__main__':
    a,b,c = sys.argv[1:]
    for r in chain(rows(a),fresh(b),noisy(c)):
        early,joint = evaluate(r)
        print(r['seed'],r['label'],early,joint)
