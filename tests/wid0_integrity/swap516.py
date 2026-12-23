# SPDX-License-Identifier: GPL-3.0-or-later
"""Compare deleting a training observation to changing its dibit,
keeping observations and RAKE decisions fixed. No truth in scoring."""
from omit516 import np, read, cached, cases, digits, inputs, shift, offsets, existing, contributions
from train516 import metric,rake

draw=(5152585,5151157,5163008,3,6,7)
fresh=[(draw,6),(draw,7)]

def check(corr,used,first,pair):
    base,drop=contributions(corr,used,*pair)
    swapped=np.zeros((2,2,40))
    for j,train in enumerate(pair):
        for h,other in enumerate([pair[1-j],first]):
            for i in range(40):
                w=train.copy()
                w[i]=other[i]
                swapped[j,h,i]=np.diff(metric(pair,rake(corr,used,w)))[0]
                if w[i]==train[i]:assert abs(swapped[j,h,i]-base[j])<1e-12
    return base,drop[:,1],swapped

def audit(t,i):
    z,adj=cached(t,i)
    b,_,corr,used=read(t,i)
    first,stock=digits(b)
    assert np.array_equal(stock,z.d[z.ini])
    v=inputs(z)
    bank=shift(v)
    scores=[existing(v,bank(k))[1] for k in offsets(v,adj,bank)[1:]]
    rivals=[np.argmax(np.where(np.arange(z.N)==z.ini,-np.inf,s)) for s in scores]
    for j in dict.fromkeys(rivals):
        pair=np.stack([stock,v.d[j]])
        base,drop,swap=check(corr,used,first,pair)
        def flips(x):return np.flatnonzero((x>0)!=(base[0]>0)).tolist()
        print(t[0],t[2],i,'errors',int(z.errors[z.ini]),int(z.errors[j]),
              'winner',[s.argmax()==j for s in scores],
              'raw top gaps',[round(float(s.max()-np.partition(s,-2)[-2]),7) for s in scores],
              'base',base.round(6).tolist(),'min drop',drop.min(1).round(6).tolist(),
              'min swap',swap.min(2).round(6).tolist(),flush=True)
        if min(base)>0:
            print('stock fit flips drop/other/first',flips(drop[0]),flips(swap[0,0]),flips(swap[0,1]),
                  'disputed among drop flips',[k for k in flips(drop[0]) if pair[0,k]!=pair[1,k]],
                  'challenger fit nonpositive',[int((x<=0).sum()) for x in [drop[1],*swap[1]]],flush=True)

if __name__=='__main__':
    for t,i in fresh+cases:audit(t,i)
