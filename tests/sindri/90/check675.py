"""Reconcile same-input taps, receiver gates and paired decisions on 150S."""
import json
import math
from pathlib import Path
import sys

from survey654 import require, unique
from track675 import SEEDS, NAMES, FRAMES


def rows(path):
    return [json.loads(s,object_pairs_hook=unique) for s in Path(path).read_text().splitlines()]


def audit(r):
    bits = []
    for b in r['blocks']:
        require(b['passed']==(b['span']>=0 and (b['margin'] is None or b['margin']>=0)),
                'quality')
        require(b['wrong']==bool(b['bits']) and all(8*b['offset']<=j<8*b['end'] for j in b['bits']),
                'bit mapping')
        bits.extend(b['bits'])
    require(len(bits)==len(set(bits))==r['stream']['overlap_bit_errors'],'errors')
    for s in ['whole','stream']:
        e = r[s]
        require(e['sequence']==1 and e['eom'] and e['n']==240 and
                e['shape']==('corrupt' if e['overlap_bit_errors'] else 'exact'),'extent')
    b = r['blocks'][7]
    require(b['before_finish'] and not b['last'] and b['decided']==776,'release')
    t = b['taps']
    require(tuple(map(int,t))==FRAMES and all(len(v)==32 and all(map(math.isfinite,v))
                                               for v in t.values()),'state')
    return t


def check(path,prior=None):
    data = rows(path)
    old = {r['pcm']:r for r in rows(prior)} if prior else {}
    roster = [(s,k,a) for s in SEEDS for k in NAMES for a in ('full','step-full')]
    require(len({r['pcm'] for r in data})==len(roster),'PCM inventory')
    first,levels,summary = {},{},[]
    for r,(s,k,a) in zip(data,roster,strict=True):
        require((r['seed'],r['task'],r['label'])==(s,'noise/150S/hold675-'+k,a),'roster')
        t = audit(r)
        b,c = r['blocks'][7:9]
        rms,n,match,left,right = b['level']
        require(first.setdefault(s,(n,match,left,right,t['250']))==
                (n,match,left,right,t['250']),'outside stress')
        if prior and s==6700101 and k in ('intact','clip'):
            z = old[r['pcm']]
            require(all(r[j]==z[j] for j in ('label','stream','whole')) and
                    all(all(v==y[j] for j,v in x.items() if j not in ('taps','level'))
                        for x,y in zip(r['blocks'],z['blocks'],strict=True)), '670 drift')
        if a=='full':
            pre = t
            levels[s,k] = rms
        else:
            require(next((f for f in t if t[f]!=pre[f]),None)=='288','first tap divergence')
            require(levels[s,k]==rms,'level')
        passed_wrong = [i for i,q in enumerate(r['blocks']) if q['before_finish'] and
                        not q['last'] and q['passed'] and q['wrong']]
        summary.append((int(r['whole']['ok']),int(r['stream']['ok']),
                        r['whole']['overlap_bit_errors'],r['stream']['overlap_bit_errors'],
                        len(b['bits']),passed_wrong))
        print(s,k,a,round(rms),n,round(math.hypot(*t['287'][10:12]),4),
              round(b['margin'],3),round(c['margin'],3),summary[-1])
    for s in SEEDS:
        require(abs(levels[s,'linear']-levels[s,'rms'])<.1,'RMS match')
    require([i for i,z in enumerate(summary) if z[-1]]==[4,5,7,16,17,19,28,29,31]
            and all(z[-1] in ([],[7]) for z in summary),'wrong release inventory')
    for i,z in enumerate(summary):
        ok = int(i%2==0 or i%12==3)
        require(z[:2]==(ok,ok) and (z[2]>0)==(z[3]>0)==(not ok or i%12==4),
                'final outcomes')
    require([z[2:5] for z in summary[4::12]]==[(3,3,3),(17,16,16),(18,19,19)]
            and [z[4] for z in summary[7::12]]==[7,3,2],'wrong counts')
    return summary


if __name__=='__main__':
    check(*sys.argv[1:])
