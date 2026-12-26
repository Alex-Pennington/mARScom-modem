# SPDX-License-Identifier: GPL-3.0-or-later
"""Transfer the three-word history fit without target or oracle selection.
Test old and updated covariance, using the same observation and frozen rivals.
"""
import numpy as np
from time import process_time
from tangent552 import weight
from clock552 import estimate, build
from midpoint551 import cases, shortlist, forecast, anchors, history_scale, models, TIMINGS, gain, predict_pair, whiten, margin
from blend551 import history
from search548 import inputs


def prediction(z,y,f,prior,s,drop,waves):
    g=np.stack([gain(z,y,f,prior,s,drop,w) for w in waves])
    return predict_pair(waves,.5*(g+history(z,prior)))


def run():
    data={n:(p,h,y) for n,p,h,y in cases()}
    cache={}
    for n,r,j,s,d in [(5471002,280,0,1,10),(5471002,280,0,1,40),
                       (5471002,280,0,1,12),(5471002,280,0,1,17),
                       (5471002,2,0,1,12),(5471002,2,1,1,12),(5471002,2,0,1,17),
                       (5481005,2,0,0,2),(5481006,3,2,0,23),(5481007,1,1,0,30)]:
        t=process_time()
        p,h,y=data[n]
        if p.seed not in cache:
            old,f,rot,prior=forecast(p,h)
            recent,lag=anchors(p,h[0][0][0].lag)[1]
            oldscale=history_scale(p,recent,lag,f,prior)
            new,ff,rr,updated,newscale=build(p,h,estimate(p,h))
            np.testing.assert_equal(f,ff)
            np.testing.assert_array_equal(rot,rr)
            cache[p.seed]=old,new,f,rot,prior,updated,oldscale,newscale
        old,new,f,rot,prior,upd,scale,ns=cache[p.seed]
        group,support,full=shortlist(p,h,y)
        assert support and full.min()>1e-7
        if r==280:
            pool=inputs(p,h,y)[0]
            assert len(pool)==689 and (group[0]^int(pool[r])).bit_count()==7
        words=[group[0],int(pool[r]) if r==280 else group[r]]
        zo,zn=old[TIMINGS.index(j)],new[TIMINGS.index(j)]
        a,b=[models(z,words)[1] for z in (zo,zn)]
        obs=y[j]*rot
        idx,L=weight(zo,a,f,prior,scale,s,d)
        jdx,M=weight(zn,b,f,upd,ns,s,d)
        np.testing.assert_array_equal(idx,jdx)
        pa=prediction(zo,obs,f,prior,s,d,a)[:,idx]
        pb=prediction(zn,obs,f,upd,s,d,b)[:,idx]
        values=[margin(whiten(W,obs[idx]),whiten(W,u)) for W in (L,M) for u in (pa,pb)]
        print(n,r,j,s,d,'old/updated by frozen/new weight',np.round(values,6),
              'CPU',round(process_time()-t,3),flush=True)


if __name__=='__main__':
    run()
