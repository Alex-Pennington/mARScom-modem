"""Check the two frozen rival thresholds and the effect of the release horizon."""
from collections import Counter
import random
import sys

from check683 import rival, read, require
from verify683 import backward, audit
from rival684 import OLD, FRESH


def exhaustive():
    # Enumerate every possible single departure, requiring six trailing zeros.
    rng = random.Random(683)
    for steps in range(7,15):
        for case in range(10):
            u = [rng.randint(-127,127) if case else 0 for _ in range(2*steps)]
            scores = []
            for mask in range(1,2**(steps-6)):
                pos = [j for j in range(steps-6) if mask>>j&1]
                if any(j-i>6 for i,j in zip(pos,pos[1:])):
                    continue
                a = b = 0
                for bit in pos:
                    a ^= 0b1101101<<bit
                    b ^= 0b1001111<<bit
                delta = sum(((a>>k)&1)*u[2*k]+((b>>k)&1)*u[2*k+1] for k in range(steps))
                scores.append((delta,pos[0],pos[-1]+6))
            require(min(scores)==rival(u)==backward(u)[:3],'short path disagreement')


def scores(r):
    b = r['blocks'][7]
    require(b['before_finish'] and b['decided']==776 and not b['last'] and
            b['passed']==(b['margin']>=0 and b['span']>=0),'release')
    x = b['signed'][:180]
    head = rival(x)
    require(head==backward(x)[:3] and sum(v<0 for v in x)==b['mismatches'],'prefix')
    cost,errors,remain,extra = audit(r)
    require(cost<=head[0],'non-nested paths')
    return head[0],cost,errors,remain,extra


def check(path,study683,prior=None):
    exhaustive()
    rows = read(path)
    earlier = read(study683)
    old = {x['pcm']:x for x in read(prior)} if prior else {}
    require(len(earlier)==17 and len(set(r['pcm'] for r in rows+earlier))==37,'inventory')
    counts = Counter()
    for r,(task,seed) in zip(rows,OLD+FRESH,strict=True):
        require((r['task'],r['seed'],r['label'])==(task,seed,'full'),'assignment')
        if prior and (task,seed) in OLD:
            prev = old[r['pcm']]
            require(all(prev[k]==r[k] for k in ('whole','stream','seed')),'final drift')
            for x,y in zip(prev['blocks'],r['blocks'],strict=True):
                require(all(x[k]==v for k,v in y.items() if k!='signed'),'release drift')
        for side in ('whole','stream'):
            require(r[side]['sequence']==1 and r[side]['n']==240,'extent')
    for group,part in [('683',earlier[:6]+earlier[8:]),('sparse',earlier[6:8]),
                       ('676',rows[:4]),('fresh',rows[4:])]:
        for r in part:
            b = r['blocks'][7]
            first,full,errors,remain,extra = scores(r)
            print(group,r['seed'],r['task'].split('/')[-1],r['label'],int(b['passed']),
                  round(b['margin']+.5,4),first,full,errors,remain,extra,
                  *(str(int(r[k]['ok']))+'/'+str(r[k]['overlap_bit_errors']) for k in ('whole','stream')))
            if b['passed']:
                for name,c in [('block',first),('available',full)]:
                    for cutoff in (0,2):
                        counts[group,name,cutoff,bool(errors),c<=cutoff] += 1
    for k in sorted(counts):
        print(k,counts[k])


if __name__=='__main__':
    check(*sys.argv[1:])
