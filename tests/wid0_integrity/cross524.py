# SPDX-License-Identifier: GPL-3.0-or-later
"""Locate the first surviving rival and test whether one or two local
soft-value edits explain the rank difference between two noise draws."""
import numpy as np
from itertools import combinations
from lock523 import bank,seeds
from list514 import digits,outputs
from vote520 import payloads
from rivals521 import same_start
from pairs521 import swaps
from missing520 import count
from prune524 import trace


def first(bits,ll,other):
    # Before the first overtake the truth prefix is best in its state.
    # Follow the single best survivor in every state of this known start.
    init=int(bits[-6:]@(1<<np.arange(5,-1,-1)))
    state=np.arange(64)
    pred=(state[:,None]>>1)+[0,32]
    step=2*pred+(state[:,None]&1)
    ss=1-2*np.array(outputs(np.arange(128)))
    cost=np.full(64,-np.inf)
    cost[init]=0.
    word=np.zeros(64,dtype=np.int64)
    active=init
    ref=0
    for j,L in enumerate(ll[np.arange(80)*11%80].reshape(40,2)):
        score=cost[pred]+(L@ss)[step]
        winner=score.argmax(1)
        cost=score[state,winner]
        word=word[pred[state,winner]]|((state&1)<<j)
        active=(2*active+bits[j])&63
        ref|=bits[j]<<j
        if word[active]!=ref:
            assert j==trace(bits,ll)[0]
            rival=bits^(((word[active]^ref)>>np.arange(40))&1)
            d=digits(np.stack([bits,rival]))
            signs=1-2*np.stack([d>>1,d&1],axis=-1)
            gap=(signs[1]-signs[0])*np.stack([ll,other]).reshape(2,40,2)
            assert gap[0].sum()>0
            print('first',j,'bits',np.flatnonzero(bits!=rival).tolist(),
                  'bins',np.flatnonzero(d[0]!=d[1]).tolist(),
                  'own vs other gap',gap.sum((1,2)).round(5).tolist())
            return


def inspect(truth,a,b):
    x=a.reshape(40,2)
    for kind,y in [('erase',0*x),('other',b.reshape(40,2))]:
        for size in [1,2]:
            bins=np.array(list(combinations(range(40),size)))
            ranks=swaps(truth,x,y,bins)
            k=ranks.argmin()
            kept=ranks<=24
            print(kind,size,'admitted',kept.sum(),'of',len(kept),
                  'best capped',ranks[k],'sets',bins[kept][:10].tolist(),flush=True)
            test=x.copy()
            test[bins[k]]=y[bins[k]]
            assert min(count(truth,test.ravel()),25)==ranks[k]
    n=count(truth,a)
    paths,scores=same_start(truth,a,n)
    d=digits(paths)
    matches=d[:-1]==d[-1]
    print('perfect single label remaining min',matches.sum(0).min(),
          'at',matches.sum(0).argmin(),'best pair',np.triu((matches.astype(int).T@matches),1)[np.triu_indices(40,1)].min())
    for k in (27,29,38):
        print('perfect',k,matches[:,k].sum())
    print('perfect 27+29',matches[:,[27,29]].all(1).sum())


if __name__=='__main__':
    z,_,_,soft=bank()
    truth=np.roll(payloads(z.d[[-1]])[0].astype(int),-6)
    for i,j in [(2,3),(3,2)]:
        a,b=soft[i,1],soft[j,1]
        print('from',seeds[i],'other',seeds[j])
        first(truth,a,b)
        inspect(truth,a,b)
