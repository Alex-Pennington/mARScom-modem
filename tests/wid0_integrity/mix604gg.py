# SPDX-License-Identifier: GPL-3.0-or-later
"""Bound a diagnostic score mixture. No word selection or receiver changes."""
from bounds604fx import Q,Constraint,limits,describe
from pool604gf import pools,h,np,matched,scores,report
from frames604fy import f


def bounds(bit,symbol,source):
    # Margin at weight a is (1-a)*bit/2 + a*symbol.
    b=Q(float(bit))/2
    d=Q(float(symbol))
    return Constraint(b,b-d,True,source)


def study(replay=report):
    lower=[]
    upper=[]
    wins=0
    seen=set()
    def collect(seed,record):
        nonlocal wins
        assert seed not in seen
        seen.add(seed)
        target,options,_,corr,used,raw=record
        pool=set(pools(options)['union'])|{x for x,_,_ in options}
        if target not in pool:
            assert seed==4801966
            return
        words=sorted(pool-{target})+[target]
        labels=np.array([h.labels(x) for x in words])
        for col,(frame,obs) in enumerate([('native',corr),('flat',raw)],1):
            for idx in (0,384,768,1152):
                m=matched(obs,used,h.labels(options[idx][0]))
                symbol,bit=scores(labels,m)
                bitgap=bit[-1]-bit[:-1]
                direct=symbol[-1]-symbol[:-1]
                prior=bool(np.all(bitgap>0))
                assert prior==(options[idx][col]==target)
                required=idx==1152 and seed in (4808152,4808102)
                if not (prior or required):
                    continue
                assert prior!=required
                wins+=int(prior)
                assert not required or np.all(direct>0)
                for j in np.flatnonzero((bitgap<=0)|(direct<=0)):
                    w=words[j]
                    source=(seed,frame,idx,int(j),f.fr.t.distance(target,w))
                    rule=bounds(bitgap[j],direct[j],source)
                    assert rule.passes(Q(0))==prior and rule.passes(Q(1))!=prior
                    (upper if prior else lower).append(rule)
    replay(collect)
    assert len(seen)==10 and wins==38
    for frame in ['native','flat','combined']:
        def subset(rules):
            return [r for r in rules if frame=='combined' or r.source[1]==frame]
        lo,hi=subset(lower),subset(upper)
        interval=limits(lo+hi)
        assert (len(lo),len(hi))=={'native':(41,0),'flat':(52,3),'combined':(93,3)}[frame]
        if frame=='native':
            assert interval[1:]==(False,Q(1),True)
            assert abs(float(interval[0])-0.8586971265)<1e-9
        else:
            assert interval is None
            lhs=max(lo,key=lambda v:v.fit/v.penalty)
            rhs=min(hi,key=lambda v:v.fit/v.penalty)
            assert lhs.source==(4808102,'flat',1152,1477,23)
            assert rhs.source==(4904698,'flat',1152,951,22)
            assert limits([lhs,rhs]) is None
        print(frame,len(lo),len(hi),describe(interval))
        for rules,op in [(lo,max),(hi,min)]:
            if rules:
                r=op(rules,key=lambda v:v.fit/v.penalty)
                a=r.fit/r.penalty
                assert 0<=a<=1 and not r.passes(a)
                print(r.source,float(r.fit),float(r.fit-r.penalty),float(a))


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    study()
