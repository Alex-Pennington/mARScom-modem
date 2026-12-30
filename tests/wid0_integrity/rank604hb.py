# SPDX-License-Identifier: GPL-3.0-or-later
"""Check all words under the same self-excluded channel-fit rule."""
from blend604ha import bound,verify,problem,np,ARMS,lists,replay,PANEL,distance

TOL=1e-7


def winner(ranges):
    """Require a positive lower bound strictly beyond every rival upper bound."""
    if len(ranges)==1:
        return next(iter(ranges))
    if not ranges:
        return None
    if not all(np.isfinite([lo,hi]).all() and lo<=hi+1e-8 for lo,hi in ranges.values()):
        raise ValueError('invalid bounds')
    best=max(ranges,key=lambda w:ranges[w][0])
    rival=max(hi for w,(lo,hi) in ranges.items() if w!=best)
    if ranges[best][0]>max(0.,rival)+TOL:
        return best
    return None


def rank(c,frames,used):
    if len(c)<2:
        return next(iter(c),None),{}
    ranges={}
    for w in sorted(c):
        words,m=problem(w,c,frames,used)
        weights,v,lo,hi=bound(m[:,1:])
        verify(np.r_[0.,weights],words,frames,used,m)
        ranges[w]=(lo,hi)
    return winner(ranges),ranges


def evaluate(seed,r,a):
    frames=[r[3],r[5]]
    outcomes=[]
    for name,c in zip(ARMS,lists(a)):
        chosen,ranges=rank(c,frames,r[4])
        outcomes.append(chosen)
        t=r[0]
        if not ranges:
            assert chosen==t
            print(seed,name,'sole correct')
            continue
        lo,hi=ranges[t]
        near=1+sum(v[0]>hi+TOL for w,v in ranges.items() if w!=t)
        far=1+sum(v[1]>=lo-TOL for w,v in ranges.items() if w!=t)
        wrong=sum(v[0]>TOL for w,v in ranges.items() if w!=t)
        unresolved=sum(v[0]<=TOL and v[1]>=-TOL for w,v in ranges.items() if w!=t)
        lead=sorted(ranges.values(),reverse=True)
        print(seed,name,'n',len(c),'truth',round(lo,6),'rank',near,far,'positive wrong',
              wrong,'near zero',unresolved,'best',round(lead[0][0],6),
              'second',round(lead[1][1],6),'errors',None if chosen is None else distance(chosen,t),
              'support',None if chosen is None else c[chosen])
    print(seed,'distinct decisions',len(set(outcomes)))


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    replay(evaluate)
