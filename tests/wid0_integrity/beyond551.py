# SPDX-License-Identifier: GPL-3.0-or-later
"""Use digit scores to find challengers outside the frozen shortlist.
Ranking never accepts a word. Only run the dense falsification check on
the strongest omitted rival at three fixed split/timing probes.
"""
import numpy as np
from search548 import inputs
from margin549 import encode
from screen551 import (cases, shortlist, forecast, anchors, history_scale, models,
                       TIMINGS, half, check, process_time)


def run():
    data = {n:(p,h,y) for n,p,h,y in cases()}
    start = process_time()
    for n,s,drop in [(5481005,0,2),(5471002,1,12),(5481006,0,23)]:
        p,h,y = data[n]
        group,support,full = shortlist(p,h,y)
        assert support and full.min()>1e-7
        pool,_,held,_ = inputs(p,h,y)
        mask = ~np.isin(pool,group)
        candidates = pool[mask]
        dig = encode(candidates)
        bank,f,rot,prior = forecast(p,h)
        recent,lag = anchors(p,h[0][0][0].lag)[1]
        scale = history_scale(p,recent,lag,f,prior)
        for j in (0,1,2):
            i = TIMINGS.index(j)
            z = bank[i]
            q = held[i,:,s].mean(0)
            q[drop] = 0
            scores = q[np.arange(40),dig].sum(1)
            w = int(candidates[scores.argmax()])
            waves = models(z,[group[0],w])[1]
            result = half(z,y[j]*rot,f,prior,s,scale,waves)
            d = int(result.argmin())
            print(n,len(pool),j,s,drop,'index',int(np.flatnonzero(pool==w)[0]),
                  'bits',(group[0]^w).bit_count(),'intact worst drop failures',
                  round(result[-1],6),round(result[d],6),d,int((result<=1e-7).sum()),
                  'CPU',round(process_time()-start,3),flush=True)
            if result[d]<=1e-7 or j==0:
                for refit in (False,True):
                    direct = check(z,y[j]*rot,f,prior,s,scale,waves,d,refit)
                    if not refit:
                        np.testing.assert_allclose(result[d],direct[1,1],atol=1e-7)
                    print('direct',refit,direct.round(6).tolist(),flush=True)
                if result[d]<=1e-7 or direct[1,1]<=1e-7:
                    return


if __name__=='__main__':
    run()
