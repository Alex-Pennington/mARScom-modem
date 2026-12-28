"""Reconcile the old PCM and decisions if available. Keep truth out of features."""
from collections import Counter
import json
from pathlib import Path
import sys

from boundary670 import OLD, NEW, configure, require


def rows(path):
    return list(map(json.loads,Path(path).read_text().splitlines()))


def check(path, *retained):
    cases = rows(path)
    earlier = {r['pcm']:r for p in retained for r in rows(p)}
    keys = [(t,s,k) for t,s in OLD+NEW for k in configure(t,s)[0]]
    require(len(keys)==len({r['pcm'] for r in cases})==33, 'coverage')
    counts = Counter()
    for r,key in zip(cases,keys,strict=True):
        require((r['task'],r['seed'],r['label'])==key, 'enrollment')
        if retained and key[:2] in OLD:
            old = earlier[r['pcm']]
            for a,b in zip(old['blocks'],r['blocks'],strict=True):
                require(all(b[k]==v for k,v in a.items()),'release drift')
            require(all(r[k]==v for k,v in old.items() if k!='blocks'), 'verdict drift')
        fast = '/300S/' in r['task']
        target = 3 if fast else 7
        for i,b in enumerate(r['blocks']):
            if not b['before_finish'] or b['last']:
                continue
            w = b['width']
            cap = min(w,b['decided']-(i+1)*w)
            m,z = b['coded'],b['zero']
            left = sum(x<0 for x in m)
            require(cap==b['look'] and 0<=cap<=w and len(set(m+z))==len(m+z)
                    and all(-2*w<=x<2*cap for x in m+z) and left==b['mismatches']
                    and sum(x<0 for x in z)+b['nonzero']==2*w,'location accounting')
            tail = sum(-12<=x<0 for x in m)
            head = sum(0<=x<12 for x in m)
            right = len(m)-left
            if b['passed']:
                counts[w,b['wrong'],left>0,right>0,tail>0 and head>0]+=1
            if i==target:
                require((i+1)*w==8*b['end']==720 and cap==(146 if fast else 56),'alignment')
                print(key, b['passed'], len(b['bits']), left, tail, head, right, r['stream']['ok'])
        if key[2]=='full':
            require(all(r[k]['shape']=='exact' and r[k]['ok'] for k in ('whole','stream')),
                    'intact or noise control')
    require(sum(counts.values())==584 and sum(n for k,n in counts.items() if k[1])==6,
            'nonterminal early passes')
    require(sum(n for k,n in counts.items() if k[-1])==4 and
            counts[90,True,True,True,True]==1 and counts[90,False,True,True,True]==2 and
            counts[180,True,True,False,False]==4, 'boundary contrast')
    bleed, = (r['blocks'][7] for r in cases if r['seed']==7000025 and r['label']=='step-full')
    require(bleed['bits']==[717,719] and bleed['coded'][:3]==[-6,-5,-3] and
            len(bleed['coded'])==36 and bleed['zero']==[48], 'known wrong')
    for r,ok in zip(cases[22::2],(False,False,True,False,True,True),strict=True):
        b = r['blocks'][7]
        require(b['passed'] and not b['wrong'] and
                all(r[k]['ok']==ok and (not ok or r[k]['shape']=='exact')
                    for k in ('whole','stream')), 'fresh decision')
    print(sorted(counts.items()))


if __name__=='__main__':
    check(*sys.argv[1:])
