# SPDX-License-Identifier: GPL-3.0-or-later
"""Compare phase alone to exact synthetic waveforms for two regressions.
No truth enters the selection or the fitted phase. Oracle is diagnostic.
"""
from dataclasses import replace
from challenge549 import (shortlist, challenge, cases, corrected, anchors,
                          np, Metric, reference, process_time)
from direct549 import oracle_omits, independent
from margin549 import replay


def run():
    for n,p,h,y in cases():
        if n not in (5481006,5471002):
            continue
        start = process_time()
        group,support,base = shortlist(p,h,y)
        assert support and base.min()>1e-7
        lag = h[0][0][0].lag
        phase = anchors(p,lag)[-1,0]
        bank,f,rot,prior = corrected(p,h,phase,lag)
        v = np.array([challenge(z,y[j]*rot,f,rot,prior,s,group)
                      for z,j in zip(bank,(1,0,2)) for s in (0,1)])
        print(n,'phase only minima',v[:,:,:3].min(0).round(4).tolist(),
              'failures',np.column_stack([(v[:,:,0]<=1e-7).sum(0),
                                          v[:,:,3:].sum(0)]).astype(int).tolist(),flush=True)
        assert group[0]==reference(p.seed,p.block)
        for rival in group[1:]:
            _,_,sd,wave,carrier,t = replay(replace(p,before=group[0],after=rival))
            np.testing.assert_allclose(wave[1],wave[0],rtol=0,atol=1e-8)
            out = []
            for z,j in zip(bank,(1,0,2)):
                for s in (0,1):
                    m = Metric(z,s,f,rot)
                    r = (y[j]-wave[1:,j])*rot
                    nom = independent(m.idx,f,r)
                    omit = oracle_omits(m,r)
                    worst = int(omit.argmin())
                    direct = independent(m.idx[m.group!=worst],f,r)
                    np.testing.assert_allclose(direct,omit[worst],atol=1e-7,rtol=0)
                    out.append([nom,omit.min(),int((omit<=1e-7).sum()),worst])
            changes = np.flatnonzero([(group[0]^rival)>>k&1 for k in range(40)])
            print(n,'changed inputs',changes.tolist(),'exact nominal/min/count/index',
                  np.round(out,3).tolist(),flush=True)
        print(n,'CPU',round(process_time()-start,3),flush=True)


if __name__=='__main__':
    run()
