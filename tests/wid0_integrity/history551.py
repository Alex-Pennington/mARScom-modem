# SPDX-License-Identifier: GPL-3.0-or-later
"""Challenge a frozen history predictor. Determine necessary conditions
on a single blend fraction, never choose it from test results.
"""
from time import process_time
import numpy as np
from blend551 import history
from midpoint551 import (shared, whiten, margin, predict_pair, cases,
                         shortlist, forecast, anchors, history_scale,
                         reference, TIMINGS, models, PROBES)


def polynomial(obs,a,b):
    # gap(t) at a+t*(b-a) under the same precision for both hypotheses
    d = b-a
    w = np.array([-1.,1.])
    c = np.array([margin(obs,a),
                  -2*w@((obs-a).conj()*d).real.sum(1),
                  w@(abs(d)**2).sum(1)])
    for t in (.5,1.):
        np.testing.assert_allclose(np.polynomial.polynomial.polyval(t,c),
                                   margin(obs,a+t*d),atol=1e-7)
    return c


def intervals(rows):
    # Strict epsilon test on each open component. Exceptional endpoints
    # are evaluated directly by the caller.
    cuts = [0.,1.]
    for c in rows:
        cuts.extend(q.real for q in np.roots((c-[1e-7,0,0])[::-1])
                    if q.imag==0 and 0<q.real<1)
    cuts = sorted(set(cuts))
    good = []
    for l,r in zip(cuts,cuts[1:]):
        t = (l+r)/2
        if (np.array(rows)@[1,t,t*t]).min()>1e-7:
            good.append((round(l,7),round(r,7)))
    return good


def run():
    data = {n:(p,h,y) for n,p,h,y in cases()}
    rows = []
    start = process_time()
    for n in (5471002,5481006,5481007,5481005,5481008):
        p,h,y = data[n]
        group,support,full = shortlist(p,h,y)
        assert support and full.min()>1e-7 and group[0]==reference(p.seed,p.block)
        bank,f,rot,prior = forecast(p,h)
        recent,lag = anchors(p,h[0][0][0].lag)[1]
        scale = history_scale(p,recent,lag,f,prior)
        checks = []
        if n in PROBES:
            r,j,s,drops = PROBES[n]
            checks += [(r,j,s,d) for d in drops]
        checks += [(r,j,s,40) for j in TIMINGS for s in (0,1)
                   for r in range(1,len(group))]
        for r,j,s,d in checks:
            z = bank[TIMINGS.index(j)]
            waves = models(z,[group[0],group[r]])[1]
            obs = y[j]*rot
            held,g,L = shared(z,obs,waves,f,prior,s,scale,d)
            a,b = [whiten(L,predict_pair(waves,u)[:,held]) for u in (g,history(z,prior))]
            c = polynomial(whiten(L,obs[held]),a,b)
            rows.append(c)
            good = intervals(rows)
            print(n,r,(group[0]^group[r]).bit_count(),j,s,d,
                  c.round(6),'history',round(c.sum(),5),'possible',good,
                  'CPU',round(process_time()-start,3),flush=True)
            if not good:
                assert min(t[0] for t in rows)<=1e-7 and min(t.sum() for t in rows)<=1e-7
                return
            if len(rows)>=24:
                return


if __name__=='__main__':
    run()
