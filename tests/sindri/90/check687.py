"""300S block 3. Diagnose sign reversals in order of transmission."""
from itertools import product
import random
import sys

from check683 import read, branches, require
from check685 import limit
from interval687 import OLD,NEW,A,B,study


def excursion(u):
    # One nonzero excursion from the reference, returning by block end.
    states = {}
    best = None
    for i in range(len(u)//2):
        states[0] = 0
        nxt = {}
        for state,cost in states.items():
            for bit in (0,1):
                if not (state or bit):
                    continue
                dest,a,b = branches(state,bit)
                score = cost+a*u[2*i]+b*u[2*i+1]
                if not dest:
                    if best is None or score<best:
                        best = score
                elif dest not in nxt or score<nxt[dest]:
                    nxt[dest] = score
        states = nxt
    return best


def interval(x):
    # Lowest signed sum, then earliest begin and end. Empty if no negative.
    best = (0,0,0)
    high = begin = total = 0
    for end,v in enumerate(x,1):
        total += v
        best = min(best,(total-high,begin,end))
        if total>high:
            high,begin = total,end
    return best


def test():
    rng = random.Random(687)
    for n in range(7,13):
        for _ in range(10):
            x = [rng.randint(-127,127) for i in range(2*n)]
            require(interval(x)==min((sum(x[i:j]),i,j)
                    for i in range(len(x)+1) for j in range(i,len(x)+1)),'interval')
            # Two closed excursions cannot fit into fewer than 14 steps.
            def cost(bits):
                return sum(x[2*i+j]*(sum(bits[i-k] for k in taps if i>=k)%2)
                           for i in range(n) for j,taps in enumerate((A,B)))
            require(excursion(x)==min(cost(bits+(0,)*6)
                    for bits in product((0,1),repeat=n-6) if any(bits)),'search')


def combine(pairs,lo=0,hi=0):
    v = [-x if lo<=p<hi else x for p,x in pairs]
    return [limit(v[j]+v[j+2],127) for i in range(0,len(v),4) for j in (i,i+1)]


def check(path,old=None):
    test()
    prior = {r['pcm']:r for r in read(old)} if old else {}
    rows = read(path)
    roster = [(t,s,k) for t,s in OLD+NEW for k in study.PHASE]
    require(len(set(r['pcm'] for r in rows))==len(roster)==20,'inventory')
    for r,key in zip(rows,roster,strict=True):
        task,seed,label = key
        require((r['task'],r['seed'],r['label'])==key,'roster')
        b = r['blocks'][3]
        pairs = b.pop('pairs')
        if old and (task,seed) in OLD:
            prev = prior[r['pcm']]
            prev.setdefault('over',None)  # absent before the local-noise observer
            require(prev==r,'663 drift')
        require(sorted(p for p,v in pairs)==list(range(720)),'permutation')
        x = [v for p,v in sorted(pairs)]
        raw = combine(pairs)
        # Compare re-encoding of emitted bytes against native mismatch counts.
        flips = set(b['bits'])
        sign = [1-2*(sum(i-k in flips for k in taps)%2)
                for i in range(540,720) for taps in (A,B)]
        require(sum(v!=0 for v in raw)==b['nonzero'] and
                sum(s*v<0 for s,v in zip(sign,raw,strict=True))==b['mismatches'],'sign')
        _,lo,hi = interval(x)
        fixed = combine(pairs,lo,hi)
        # Exploratory comparison after the truth-selected intervals.
        # Undo truth alignment to express raw signs relative to the
        # continuous re-encoding of the released bits, including carry.
        observed = [(p,v*sign[2*(i//4)+i%2]) for i,(p,v) in enumerate(pairs)]
        _,a,z = interval([v for p,v in sorted(observed)])
        blind = combine(pairs,a,z)
        print(seed,label,int(b['passed']),len(flips),sum(v<0 for v in x),
              lo,hi,sum(v<0 for v in x[lo:hi]),excursion(raw),excursion(fixed),a,z,excursion(blind),
              *[(r[k]['ok'],r[k]['overlap_bit_errors'],r[k]['sequence'],r[k]['n'])
                for k in ('stream','whole')])


if __name__=='__main__':
    check(*sys.argv[1:])
