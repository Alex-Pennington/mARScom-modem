"""Bound all flags defined by at least k decisions with cost gap <= g."""
from bisect import bisect_right
import sys

from flag818 import FRESH, CASES, gaps, check, read, replay, require
from survivor802 import CASES as HELD
from shift812 import CASES as SHIFTED
from center813 import CASES as CENTER


def collect(path,roster,seen):
    rows = []
    for r,key in zip(read(path),roster,strict=True):
        require((r['task'],r['seed'])==key and r['pcm'] not in seen,'identity')
        seen.add(r['pcm'])
        b = r['blocks'][7]
        d = b['snapshot']
        replay(d)
        if not r['stream']['ok']:
            require(key==('noise/150S/hold812early-noise',8120101) and not b['passed']
                    and not r['stream']['overlap_bit_errors'],'unexpected rejection')
            print('excluded exact rejection',key)
            continue
        require(r['stream']['sequence']==1 and b['passed']
                and b['before_finish'] and len(b['bits'])==r['stream']['overlap_bit_errors'],
                'release')
        v = sorted(x for x,_ in gaps(d['soft'],d['emitted']))
        require(len(v)==96 and v[0]>=0,'gaps')
        rows.append((str(r['seed'])+'-'+r['task'].split('/')[-1],bool(b['bits']),v))
    return rows


def bounds(rows):
    wrong = [(s,v) for s,b,v in rows if b]
    exact = [(s,v) for s,b,v in rows if not b]
    intervals = {}
    for i in range(96):
        low = max(v[i] for _,v in wrong)
        high = min(v[i] for _,v in exact)-1
        if low<=high:
            intervals[i+1] = low,high
    # Independent threshold enumeration at all count transitions.
    transitions = sorted({x for _,_,v in rows for x in v})
    accepted = set()
    best = 0
    for x in transitions:
        counts = [bisect_right(v,x) for _,v in wrong]
        k0 = max(bisect_right(v,x) for _,v in exact)+1
        best = max(best,sum(c>=k0 for c in counts))
        for k in range(k0,min(counts)+1):
            accepted.add((k,x))
    require(accepted=={(k,x) for k,(a,b) in intervals.items() for x in transitions if a<=x<=b},
            'threshold cross-check')
    dominance = [(s,t) for s,v in wrong for t,u in exact
                 if all(x>=y for x,y in zip(v,u,strict=True))]
    print('sizes',len(wrong),len(exact),'best with zero false flags',best,
          'separating ranks',len(intervals),'integer rules',sum(b-a+1 for a,b in intervals.values()),
          'dominance',dominance)
    return intervals


def run(first,second,held,shifted,center):
    check(first,second)
    seen = set()
    train = collect(first,FRESH,seen)+collect(second,CASES,seen)
    intervals = bounds(train)
    test = collect(held,HELD,seen)
    require({s.split('-')[0] for s,_,_ in train}.isdisjoint(s.split('-')[0] for s,_,_ in test),
            'payload overlap')
    if intervals:
        # Fixed selection before reading the held set. Prefer the lowest
        # separating rank and the smallest threshold for that rank.
        k = min(intervals)
        g = intervals[k][0]
        print('first',k,g,[(s,b,v[k-1],v[k-1]<=g) for s,b,v in test])
    joint = bounds(train+test)
    require(all(k in intervals and intervals[k][0]<=a<=b<=intervals[k][1]
                for k,(a,b) in joint.items()),'nested bounds')
    print('joint first ranks',list(joint.items())[:5])
    extra = collect(shifted,SHIFTED,seen)+collect(center,CENTER,seen)
    require(len(extra)==23 and len(seen)==45 and
            {s.split('-')[0] for s,_,_ in train+test}.isdisjoint(s.split('-')[0] for s,_,_ in extra),
            'extra controls')
    if joint:
        k = min(joint)
        g = joint[k][0]
        print('first survivor',k,g,[(s,b,v[k-1]) for s,b,v in extra if b!=(v[k-1]<=g)])
    final = bounds(train+test+extra)
    print('all first ranks',list(final.items())[:5])


if __name__=='__main__':
    run(*sys.argv[1:])
