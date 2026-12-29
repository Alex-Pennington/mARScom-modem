"""Check exact change-of-units controls, then score held-out rolling outputs."""
from collections import Counter
import sys

from taps810 import CASES, require
from check802 import read, replay, signed, backward, rival
from check689 import changes, decode
from check694 import marker


def evaluate(d,v):
    u = d['soft'][:1260]+v+d['soft'][1440:]
    out = decode(u)
    ref = signed(u,d['truth'])[1260:1440]
    best,start,end,_ = backward(ref)
    require((best,start,end)==rival(ref),'cost')
    return out, best


def check(rows):
    totals = Counter()
    seen = set()
    pairs = {}
    for r,(task,seed) in zip(rows,CASES,strict=True):
        require((r['task'],r['seed'],r['label'])==(task,seed,'full'),'roster')
        require(r['pcm'] not in seen,'repeated PCM')
        seen.add(r['pcm'])
        b = r['blocks'][7]
        d = b['snapshot']
        require(pairs.setdefault(seed,d['truth'])==d['truth'],'control payload')
        replay(d)
        unity,scaled,trial,direct = b['taps810']
        require(unity==scaled==d['soft'][1260:1440] and trial==direct,'units')
        require(all(len(v)==180 and all(type(x)==int and -127<=x<=127 for x in v)
                    for v in (unity,trial)),'soft')
        old,c0 = evaluate(d,unity)
        new,c1 = evaluate(d,trial)
        require(old==d['emitted'] and len(old)==len(new)==776,'trace')
        before,after = (changes(v,d['truth'][:776]) for v in (old,new))
        require(sorted(before)==b['bits'] and b['passed'] and b['before_finish']
                and len(r['blocks'])==22 and all(x['passed'] for x in r['blocks'])
                and r['stream']['ok'] and r['stream']['sequence']==1
                and r['stream']['n']==240 and r['stream']['eom']
                and r['stream']['overlap_bit_errors']==len(before),'stock release')
        kind = task.split('-')[-1]
        counts = dict(old=len(before),trial=len(after),new=len(after-before),
                      gain=int(bool(before) and not after),loss=int(not before and bool(after)),
                      outside=sum(j<624 or j>=720 for j in after),
                      marker=int(marker(new)!=marker(old)))
        print(seed,kind,r['stream'],int(b['passed']),c0,c1,counts)
        totals.update({kind+'_'+k:v for k,v in counts.items()})
    require(len(seen)==8 and len({tuple(x) for x in pairs.values()})==4,'independence')
    print(dict(totals))
    return totals


if __name__=='__main__':
    check(read(sys.argv[1]))
