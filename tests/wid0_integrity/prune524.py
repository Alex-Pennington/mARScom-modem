# SPDX-License-Identifier: GPL-3.0-or-later
"""Trace pruning and exact rank in one known start state. Labels diagnostic only."""
import numpy as np
from lock523 import bank, seeds
from list514 import outputs, digits
from missing520 import count
from vote520 import payloads
from bins520 import within


def trace(bits,ll,width=24):
    init=int(bits[-6:]@(1<<np.arange(5,-1,-1)))
    state=np.arange(64)
    pred=(state[:,None]>>1)+[0,32]
    step=2*pred+(state[:,None]&1)
    branch=ll[np.arange(80)*11%80].reshape(40,2)@(1-2*np.array(outputs(np.arange(128))))
    scores=np.full((64,width),-np.inf)
    scores[init,0]=0.
    paths=np.zeros_like(scores,dtype=np.int64)
    s=init
    ref=0
    ranks=[]
    first=None
    for j,bit in enumerate(bits):
        ref|=bit<<j
        s=(2*s+bit)&63
        costs=(scores[pred]+branch[j,step,None]).reshape(64,2*width)
        cand=paths[pred].reshape(costs.shape)|((state&1)<<j)[:,None]
        order=np.argsort(-costs,axis=1,kind='stable')
        ix=order[s]
        r=np.flatnonzero((cand[s,ix]==ref)&np.isfinite(costs[s,ix])).item()
        ranks.append(r+1)
        if r and first is None:
            first=j
        if r>=width or j==39:
            rival=ix[width-1 if r>=width else 0]
            diff=np.flatnonzero(((cand[s,rival]^ref)>>np.arange(40))&1)
            delta=costs[s,rival]-costs[s,ix[r]]
            return first,j,ranks,diff,delta
        paths=np.take_along_axis(cand,order[:,:width],axis=1)
        scores=np.take_along_axis(costs,order[:,:width],axis=1)


def inspect(truth,ll):
    rank=count(truth,ll)
    first,step,ranks,diff,delta=trace(truth,ll)
    print('rank',rank,'first overtaken',first,'last step',step,'last ranks',ranks[-10:],
          'rival bits',diff.tolist(),'gap',round(delta,6))
    assert min(rank,25)==min(ranks[-1],25)
    assert rank>24 or step==39
    # Close a rival prefix using the same remaining bits. Both paths are
    # in the same state and therefore have identical future branch scores.
    rival=truth.copy()
    rival[diff]^=1
    u=digits(np.stack([truth,rival]))
    metrics=(1-2*np.stack([u>>1,u&1],axis=2))*ll.reshape(40,2)
    gaps=np.diff(metrics.sum(2),axis=0)[0]
    np.testing.assert_allclose(gaps.sum(),delta,atol=1e-10,rtol=0)
    k=np.flatnonzero(gaps)
    print('bin contributions',[(int(i),round(float(gaps[i]),4)) for i in k])
    return rank


if __name__=='__main__':
    z,adj,obs,soft=bank()
    truth=np.roll(payloads(z.d[[-1]])[0].astype(int),-6)
    assert np.array_equal(digits(truth[None])[0],z.d[-1])
    for i in [2,3]:
        for j in (0,1):
            print(seeds[i],j,flush=True)
            inspect(truth,soft[i,j])
    for n,ll in zip(seeds,soft):
        # Fixed receiver-only perturbations to test sensitivity of admission.
        unit=ll/np.abs(ll).sum(1,keepdims=True)
        erase=np.broadcast_to(ll[1],(40,80)).copy().reshape(40,40,2)
        erase[np.arange(40),np.arange(40)]=0
        rank=within(truth,np.vstack([ll,unit.sum(0),erase.reshape(40,80)]))
        print(n,'ranks capped at 25, first/refined/equal blend',rank[:3].tolist(),
              'admitted after dropping Walsh symbol',np.flatnonzero(rank[3:]<=24).tolist())
