# SPDX-License-Identifier: GPL-3.0-or-later
"""Cross-check incompatible fixed weighting constraints with nested
training deletions and matched covariance. Same two rivals in both tests.
"""
from matched551 import (cases, shortlist, forecast, anchors, history_scale, models,
                        TIMINGS, check, process_time)
import numpy as np


def run():
    data = {n:(p,h,y) for n,p,h,y in cases()}
    start = process_time()
    for n,r,j,s,d in [(5471002,2,1,1,12),(5481005,2,0,0,2)]:
        p,h,y = data[n]
        group,support,full = shortlist(p,h,y)
        assert support and full.min()>1e-7
        bank,f,rot,prior = forecast(p,h)
        recent,lag = anchors(p,h[0][0][0].lag)[1]
        scale = history_scale(p,recent,lag,f,prior)
        z = bank[TIMINGS.index(j)]
        waves = models(z,[group[0],group[r]])[1]
        for refit in (False,True):
            gaps = check(z,y[j]*rot,f,prior,s,scale,waves,d,refit)
            a,m,b = gaps[0]
            c = [a,4*m-3*a-b,2*(a+b-2*m)]
            roots = np.roots((np.array(c)-[1e-7,0,0])[::-1])
            print(n,r,j,s,d,refit,'weight x prediction',gaps.round(6).tolist(),
                  'fixed roots',roots.round(8),'CPU',round(process_time()-start,3),flush=True)


if __name__=='__main__':
    run()
