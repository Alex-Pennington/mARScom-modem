"""Test sign interval selection using only pairs of repeated soft observations."""
import random
import sys
from check690 import fresh, rows, inspect, decode, changes, counts, combine, require


def weight(x,y):
    v = min(abs(x),abs(y))
    return -v if x*y<0 else v


def direct(pairs,lo,hi):
    return sum(weight(x,y) for i,(j,x) in enumerate(pairs) if i%4<2
               for k,y in [pairs[i+2]] if (lo<=j<hi)!=(lo<=k<hi))


def select(pairs,span):
    # In deinterleaved order the two copies of a coded bit are at i and i^2.
    n = len(pairs)
    require(n%4==0 and sorted(j for j,x in pairs)==list(range(n)),'pair map')
    links = [None]*n
    for i,(j,x) in enumerate(pairs):
        k,y = pairs[i^2]
        links[j] = (k,weight(x,y))
    best = (0,0,0)
    for lo in range(n):
        score = 0
        for j in range(lo,min(lo+span,n)):
            k,w = links[j]
            score += -w if lo<=k<j else w
            if score<best[0]:
                best = score,lo,j+1
    require(best[0]==direct(pairs,*best[1:]),'score')
    return best


def test():
    rng = random.Random(691)
    for n in (4,8,12,16,20):
        for _ in range(16):
            pairs = [(j,rng.randint(-7,7)) for j in rng.sample(range(n),n)]
            span = rng.randint(1,n)
            brute = min((direct(pairs,a,b),a,b) for a in range(n)
                        for b in range(a,min(a+span,n)+1))
            require(select(pairs,span)==brute,'search')


def grade(r):
    u,native,ref,restored = inspect(r)
    b = r['blocks'][3]
    if 'raw' in b:
        pairs = [(p,b['raw'][p]) for p,_ in b['pairs']]
        pairs += [(p+720,b['next'][p]) for p,_ in b['pairs']]
        require(pairs==restored,'observations')
    else:
        pairs = restored
    cost,lo,hi = select(pairs,720)
    alternate = decode(u[:1080]+combine(pairs,lo,hi)) if hi-lo>=90 else native
    before,after = changes(native,ref),changes(alternate,ref)
    return cost,lo,hi,int(hi-lo>=90),len(before),counts(after),len(after-before),len(changes(native,alternate))


if __name__=='__main__':
    test()
    for group,path in zip((rows,fresh),sys.argv[1:],strict=True):
        for r in group(path):
            print(r['seed'],r['label'],*grade(r))
