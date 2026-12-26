# SPDX-License-Identifier: GPL-3.0-or-later
"""Freeze history, corrected pulse, shortlist and noise. Toggle current
training and scoring noise separately. Clean target is diagnostic only.
"""
from challenge549 import (cases, shortlist, np, Metric, process_time, fit,
                          precision, delete, anchors, corrected, reference)
from margin549 import models, replay


def run():
    for n,p,h,y in cases():
        if n not in (5481006,5471002):
            continue
        start = process_time()
        group,support,base = shortlist(p,h,y)
        assert support and base.min()>1e-7 and group[0]==reference(p.seed,p.block)
        pair = [group[0],group[3 if n==5481006 else 2]]
        assert (pair[0]^pair[1]).bit_count()==(5 if n==5481006 else 12)
        params = anchors(p,h[0][0][0].lag)[-1]
        bank,f,rot,prior = corrected(p,h,*params)
        clean = replay(p)[3][0]
        values = []
        for z,j in zip(bank,(1,0,2)):
            x = models(z,pair)[1]
            for side in (0,1):
                m = Metric(z,side,f,rot)
                pr = precision(m)
                table = []
                for train in (clean,y):
                    gains = np.stack([fit(z,train[j]*rot,f,prior,side,u) for u in x],axis=1)
                    prediction = (gains*x[None]).sum(-1)
                    for score in (clean,y):
                        gap,omit = delete(m,pr,score[j]*rot-prediction)
                        table.append(np.vstack([[gap,gap],omit]))
                values.append(table)
        a = np.array(values).transpose(1,0,2,3)
        where = np.unravel_index(a[3,:,1:,1].argmin(),a[3,:,1:,1].shape)
        s,k = map(int,where)
        v = a[:,s,k+1,1]
        print(n,'no noise, score, train, both. min nominal, delete, refit',
              np.column_stack([a[:,:,0,0].min(1),a[:,:,1:].min((1,2))]).round(4).tolist(),
              'failures',np.column_stack([(a[:,:,0,0]<=1e-7).sum(1),
                                          (a[:,:,1:]<=1e-7).sum((1,2))]).tolist(),
              'worst timing, training parity, omitted',[(1,0,2)[s//2],s%2,k],
              'scores',v.round(4).tolist(),'interaction',round(v[3]-v[1]-v[2]+v[0],4),
              'CPU',round(process_time()-start,3),flush=True)


if __name__=='__main__':
    run()
