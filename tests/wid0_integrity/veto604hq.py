# SPDX-License-Identifier: GPL-3.0-or-later
"""Joint agreement test on fixed 604fy/gt/hd/hp proposals only."""
from transfer604hp import GT,HD,FRESH,fy,paired,scores,replay,distance
from phase604ho import EPS


def check(arms):
    a,b=arms
    gain,phase=paired(a),paired(b)
    both=gain if gain==phase else None
    if phase is None or len(b[0])==1:
        return gain,phase,both,None
    gap=min(d[phase]-max(v for w,v in d.items() if w!=phase) for d in b)
    assert gap>EPS
    return gain,phase,both,gap


def evaluate(seed,r):
    t,opts,c,corr,used,raw=r
    assert c==fy.u.pools(opts)['shared']
    arms=list(zip(scores(c,corr,used),scores(c,raw,used)))
    gain,phase,both,gap=check(arms)
    def verdict(w):
        return 'A' if w is None else ('E' if w==t else 'W')
    if len(c)==1:
        assert both==next(iter(c))
    labels=''.join(map(verdict,(gain,phase,both)))
    print(seed,len(c),c[t],labels,'errors',
          [None if w is None else distance(t,w) for w in (gain,phase)],
          'margin',None if gap is None else round(gap,9))
    return seed,labels,gap


def summarize(records):
    rows=[x for group in records.values() for x in group]
    assert len(rows)==len({r[0] for r in rows})==22
    for group,part in records.items():
        print(group,'lost correct',sum(l[0]=='E' and l[2]!='E' for _,l,_ in part),
              'wrong remaining',sum(l[2]=='W' for _,l,_ in part))
    lo=min((v,s) for s,l,v in rows if v is not None and l[1]=='E')
    hi=max((v,s) for s,l,v in rows if v is not None and l[1]=='W')
    print('smallest correct phase lead',lo,'largest wrong',hi)
    return lo[0]-hi[0]


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    groups={key:[] for key in ('fy','gt','hd','hp')}
    fy.report(lambda seed,r:groups['fy'].append(evaluate(seed,r)))
    for key,panel in [('gt',GT),('hd',HD),('hp',FRESH)]:
        replay(panel,{},lambda seed,r:groups[key].append(evaluate(seed,r)))
    summarize(groups)
