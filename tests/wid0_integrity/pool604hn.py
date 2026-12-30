# SPDX-License-Identifier: GPL-3.0-or-later
"""Challenge equal source pooling away from 4808102, with explicit edge handling."""
from overlap604hm import (np,indices,edits,distance,h,rake,strict,
                          f,dual,build,TemporaryDirectory,Path)
from within604hk import PRIOR,KNOWN,FRESH
from fractions import Fraction

# First shared index -> (support, error bits, unshifted counts), from 604hl.
RIVALS={
    4902794:{12:(194,16,(21,17,19)),316:(4,16,(2,4,4))},
    4904698:{13:(94,22,(4,12,7))},
    4904735:{0:(283,27,(5,9,9)),14:(350,23,(7,6,7)),23:(24,18,(3,10,2)),
             67:(9,19,(0,7,4)),160:(13,20,(6,10,5)),218:(7,26,(7,6,17))}}


def plan(source):
    n=len(source)
    if n<4 or source!=sorted(set(source)):
        raise ValueError('need >=4 ordered distinct sources')
    ranks=[k*n//4+shift for shift in (0,-1,1) for k in (1,2,3)]
    # A wrap is a separate sensitivity control. Never accept it as a full panel.
    return [source[k%n] for k in ranks],min(ranks)<0 or max(ranks)>=n


def unique_measure(exe,r,w,where):
    t,opts,c,corr,used,raw=r
    a=opts[where][0]
    soft=np.stack([rake(z,used,h.labels(x)).reshape(40,2) for x in [a]+edits(a)
                   for z in (corr,raw)]).reshape(41,2,40,2)
    wins,ties=strict(exe,w,soft)
    assert not ties and wins[0].all()
    return int(wins[1:].all(axis=1).sum())


def aggregate(values,excluded,order):
    wins=sum(values[i] for i in order)
    drop=sum(excluded[i][0] for i in order)
    lost=sum(excluded[i][1] for i in order)
    if not 0<=lost<=drop<40*len(order) or not 0<=wins-lost<=40*len(order)-drop:
        raise ValueError('invalid exclusion')
    return wins,drop,lost,Fraction(wins-lost,40*len(order)-drop)


def measure(r,w,base,exe,recheck):
    t,opts,c,corr,used,raw=r
    original={a:(x,y) for a,x,y in opts}
    assert len(original)==1536
    sources=[i for i,(_,x,y) in enumerate(opts) if x==y==w]
    order,wrap=plan(sources)
    assert order[:3]==indices(opts,w)
    values=dict(zip(order[:3],base))
    excluded={}
    for i in dict.fromkeys(order):
        if recheck or i not in values:
            got=unique_measure(exe,r,w,i)
            assert got==values.get(i,got)
            values[i]=got
        # All baseline edit ties were ruled out in 604hl.
        overlaps=[original[x] for x in edits(opts[i][0]) if x in original]
        excluded[i]=(len(overlaps),overlaps.count((w,w)))
    wins,drop,lost,retained=aggregate(values,excluded,order)
    print('wrap' if wrap else 'full','first',sources[0],'N',c[w],'errors',distance(t,w),
          'unique sources',len(values),'base',sum(base),'pooled',wins,
          'known',drop,lost,'unseen',retained,'one per source',sum(values.values()),
          'of',40*len(values),flush=True)
    return np.array([sum(base),wins,retained,Fraction(sum(values.values()),40*len(values))],
                    dtype=object),wrap


def evaluate(seed,r,exe,recheck=False):
    if seed not in RIVALS:
        return
    t,opts,c,_,_,_=r
    print('signal',seed)
    n,_,where,counts=PRIOR[seed][0]
    assert (n,where)==(c[t],indices(opts,t))
    correct,edge=measure(r,t,counts,exe,recheck)
    assert not edge
    seen={t}
    for i,(votes,errors,base) in RIVALS[seed].items():
        _,x,y=opts[i]
        assert x==y and x not in seen and (c[x],distance(t,x))==(votes,errors)
        assert all(a!=x or b!=x for _,a,b in opts[:i])
        seen.add(x)
        value,wrap=measure(r,x,base,exe,recheck)
        print('difference',i,'control' if wrap else 'primary',*(correct-value))


def replay(callback):
    panel=[(k,a) for k,a in KNOWN+FRESH if a[0] in RIVALS]
    assert len(panel)==len(RIVALS)
    patch=f.a.patch.object
    raw=h.OBS.replace('C603','Flat').replace('=corr[i]','=raw604fr[i]')
    with patch(h,'OBS',h.OBS+raw),patch(f,'extract',dual),patch(f,'WRONG',set(RIVALS)):
        f.run({},panel,callback)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    with TemporaryDirectory() as tmp:
        exe=Path(tmp)/'closed'
        build(exe)
        replay(lambda s,r:evaluate(s,r,exe,True))
