# SPDX-License-Identifier: GPL-3.0-or-later
"""Falsify the affine history estimate and its clean-geometry counterpart.
Known channel geometry enters only the retrospective control arm.
"""
import numpy as np
from time import process_time
from tangent552 import weight
from drift552 import estimate_drift, build, warped
from alignment549 import read,BAND
from midpoint551 import cases,shortlist,forecast,anchors,history_scale,models,TIMINGS,whiten,margin
from transfer552 import prediction
from search548 import inputs

# From warp552 pairwise clean projections. These are diagnostic offsets,
# never a receiver rule. Use one per fixed propagation.
ORACLE={5350501:(-.3832704,-10.0101635,-.1059536),
        5411503:(.4840279,-18.9994229,-.0951341)}


def run():
    data={n:(p,h,y) for n,p,h,y in cases()}
    cache={}
    for n,r,j,s,d in [(5471002,280,0,1,10),(5471002,280,0,1,40),
                       (5471002,2,0,1,12),(5471002,2,0,1,17),
                       (5481005,2,0,0,2),(5481006,3,2,0,23),(5481007,1,1,0,30)]:
        start=process_time()
        p,h,y=data[n]
        if p.seed not in cache:
            old,f,rot,prior=forecast(p,h)
            recent,lag=anchors(p,h[0][0][0].lag)[1]
            scale=history_scale(p,recent,lag,f,prior)
            new,ff,rr,upd,ns=build(p,h,estimate_drift(p,h))
            ph,delay,drift=ORACLE[p.seed]
            # Hold the earlier-word prior and data fixed in this oracle arm.
            oracle=[warped(p.z,BAND,read(p.seed).frequency,delay,ph+j-1,drift)
                    for j in TIMINGS]
            np.testing.assert_equal(f,ff)
            np.testing.assert_array_equal(rot,rr)
            cache[p.seed]=old,new,oracle,f,rot,prior,upd,scale,ns
        old,new,oracle,f,rot,prior,upd,scale,ns=cache[p.seed]
        group,support,full=shortlist(p,h,y)
        assert support and full.min()>1e-7
        if r==280:
            pool=inputs(p,h,y)[0]
            assert len(pool)==689 and (group[0]^int(pool[r])).bit_count()==7
        pair=[group[0],int(pool[r]) if r==280 else group[r]]
        oldz,newz,oz=(b[TIMINGS.index(j)] for b in (old,new,oracle))
        a,b,c=[models(z,pair)[1] for z in (oldz,newz,oz)]
        obs=y[j]*rot
        idx,L=weight(oldz,a,f,prior,scale,s,d)
        ix,M=weight(newz,b,f,upd,ns,s,d)
        np.testing.assert_array_equal(ix,idx)
        pa=prediction(oldz,obs,f,prior,s,d,a)[:,idx]
        pb=prediction(newz,obs,f,upd,s,d,b)[:,idx]
        pc=prediction(oz,obs,f,prior,s,d,c)[:,idx]
        out=[margin(whiten(W,obs[idx]),whiten(W,u)) for W,u in ((L,pa),(L,pb),(M,pb),(L,pc))]
        print(n,r,j,s,d,'old, affine frozen, affine matched, exact geometry frozen',
              np.round(out,6),'CPU',round(process_time()-start,3),flush=True)


if __name__=='__main__':
    run()
