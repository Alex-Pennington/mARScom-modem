# SPDX-License-Identifier: GPL-3.0-or-later
"""Summarize deterministic outcomes separately from host timing."""
from predictive_panel import jobs,json
from math import comb
from hashlib import sha256
from collections import defaultdict,Counter
from statistics import median
import random
def pct(values,p):
    return sorted(values)[round((len(values)-1)*p)]
def summarize(rows):
    q=Counter(a[0]+b[0] for t,(a,b) in rows)
    return [sum(q[k] for k in q if k[i]==c) for i in [0,1] for c in 'EWM']+[q['ME']+q['WE'],q['EM']+q['EW'],q['EW']+q['MW'],sum(b[8] for t,(a,b) in rows)]
def digest(rows):
    return sha256(json.dumps([[t,[a[:9]+a[-1:] for a in arms]] for t,arms in rows],separators=(',',':')).encode()).hexdigest()
def groups(rows):
    g=defaultdict(list)
    for t,arms in rows:
        k=(t[4],t[5],t[6],t[7]) if t[8]=='dual' and t[1]==-3 else (t[8],t[1],t[6],t[7])
        g[k].append((t,arms))
    return g
def interval(rows):
    rng=random.Random(470)
    cells=[[int(b[0]=='E')-int(a[0]=='E') for t,(a,b) in group] for group in groups(rows).values()]
    cells=[x for x in cells if any(x)]
    samples=[sum(sum(rng.choices(x,k=len(x))) for x in cells)/len(rows) for i in range(10000)]
    return pct(samples,.025),pct(samples,.975)
def timing(rows):
    for arm in (0,1):
        l=[r[arm] for t,r in rows]
        print('arm',arm,'calls, overrides proposed, blocked, acquired, identified, exact bits, exact bits/cpu s',*[sum(v[i] for v in l) for i in [6,7,8,1,2]],sum(v[4] for v in l if v[0]=='E'),round(sum(v[4] for v in l if v[0]=='E')*1e9/sum(v[9] for v in l),3))
        for i in [9,10,11,12]:
            z=[v[i]/1e6 for v in l]
            print(i,'total / median / p95 ms',*[round(x,5) for x in [sum(z),median(z),pct(z,.95)]])
    print('RSS KiB',max(v[13] for t,r in rows for v in r))
    for order in ['01','10','all']:
        pairs=[(a[9],b[9]) for t,(a,b) in rows if order=='all' or t[-1]==order]
        print(order,len(pairs),round(100*sum(b-a for a,b in pairs)/sum(a for a,b in pairs),4))
    print('check CPU us per attempt',sum(b[12] for t,(a,b) in rows)/1e3/sum(b[7] for t,(a,b) in rows))
    rng=random.Random(471)
    strata=[[ (a[9],b[9]) for t,(a,b) in g if t[-1]==o] for g in groups(rows).values() for o in ['01','10']]
    ratios=[]
    for _ in range(5000):
        x,y=zip(*(pair for g in strata for pair in rng.choices(g,k=len(g))))
        ratios.append((sum(y)/sum(x)-1)*100)
    print('CPU ratio delta 95% percentile interval',pct(ratios,.025),pct(ratios,.975))
if __name__=='__main__':
    rows=list(map(json.loads,open('predictive.jsonl')))
    assert [t for t,_ in rows]==list(jobs())
    print('digest',digest(rows))
    for k,g in groups(rows).items():print(k,summarize(g))
    for name,g in [('primary',rows[:864]),('high',rows[864:972]),('single',rows[972:1068]),('null',rows[1068:]),('all',rows)]:
        print(name,summarize(g),Counter(a[0]+b[0] for t,(a,b) in g))
    for j in [4,5,7]:
        for key in sorted({t[j] for t,r in rows[:864]}):
            print(j,key,summarize([(t,r) for t,r in rows[:864] if t[j]==key]))
    w,l=summarize(rows[:864])[6:8]
    print('primary p',min(1,2*sum(comb(w+l,i) for i in range(min(w,l)+1))/2**(w+l)),interval(rows[:864]))
    timing(rows)
