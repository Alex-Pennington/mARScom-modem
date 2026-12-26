# SPDX-License-Identifier: GPL-3.0-or-later
"""Hold split rivals fixed. Separate noise in gain training from noise
in scoring. Compare to exact full-waveform templates and new innovations.
The full-signal pick is selected without truth. No EOM or admission change.
"""
from dataclasses import replace
from rival548 import (pairs, archive, np, prepare, original, closed, stock,
                      reference, digits, process_time)
from prune548 import predict, replay, white, sample, generate


def disputed(p,h):
    bank,_,f,rot,prior = h
    pools,_ = original(p,h,p.z.y)
    full = [predict(z,p.z.y[j]*rot,f,prior)[0] for (z,_,_),j in zip(bank,(1,0,2))]
    universe = np.unique(np.concatenate(pools+[closed(q)[0] for q in full]+
                                        [np.array(stock.block(p.seed,p.block)[1])]))
    d = digits((universe[:,None]>>np.arange(40))&1)
    def leader(q):
        return int(universe[q[np.arange(40),d].sum(1).argmax()])
    pick = leader(full[0])
    rivals = [leader(predict(z,p.z.y[j]*rot,f,prior,side=0)[0])
              for (z,_,_),j in zip(bank,(1,0,2))]
    assert len(set(rivals))==1 and rivals[0]!=pick
    return pick,rivals[0]


def gap(z,y,g,f,d):
    idx = (np.arange(len(y))//96%2==1)
    k = (z.start+np.arange(len(y)))//64
    avg = z.bank.mean(1)
    mu = avg.sum(0).T
    out = np.zeros(40)
    for i in range(40):
        take = idx & (k==i)
        if not take.any():
            continue
        x = (z.bank[i,d[:,i]]-avg[i]).transpose(0,2,1)[:,take]+mu[take]
        err = y[take]-(x*g[take]).sum(2)
        v = (abs(white(take.sum(),f)@err.T)**2).sum(0)
        out[i] = v[1]-v[0]
    return out


def examine(p,first,count):
    bank,old,f,rot,prior = h = archive(p)
    pick,other = disputed(p,h)
    truth = reference(p.seed,p.block)
    assert pick==truth
    d = digits((np.array([pick,other])[:,None]>>np.arange(40))&1)
    _,_,sd,grids,carrier,t = replay(replace(p,before=pick,after=other))
    np.testing.assert_allclose(grids[0],grids[1],atol=1e-10,rtol=0)
    z = bank[0][0]
    clean = grids[0,1]*rot
    obs = p.z.y[1]*rot
    odd = np.arange(len(clean))//96%2==1
    k = (z.start+np.arange(len(clean)))//64
    def exact(y):
        err = y-grids[1:,1]*rot
        total = np.zeros(2)
        for i in range(40):
            m = (k==i)&odd
            if m.any():
                total += (abs(white(m.sum(),f)@err[:,m].T)**2).sum(0)
        return total[1]-total[0]
    def fit(y):
        q,g = predict(z,y,f,prior,side=0)
        v = q[np.arange(40),d].sum(1)
        np.testing.assert_allclose(gap(z,y,g,f,d).sum(),v[0]-v[1],atol=1e-7)
        return g
    gc,go = fit(clean),fit(obs)
    table = np.array([[gap(z,y,g,f,d) for y in (clean,obs)] for g in (gc,go)])
    assert table[1,1].sum()<0
    print(p.seed,'rival errors',(truth^other).bit_count(),'changed digits',
          int((d[0]!=d[1]).sum()),'fit x test',table.sum(2).round(3).tolist(),
          'exact',np.round([exact(clean),exact(obs)],3).tolist(),flush=True)
    key = np.argmin(table[1,1])
    print('worst interval',key,round(table[1,1,key],3),
          'without',round(table[1,1].sum()-table[1,1,key],3),flush=True)
    if count:
        scores = []
        for wave in generate(list(range(first,first+count)))[1]:
            y = clean+sd*sample(wave,carrier,t[1])*rot
            g = fit(y)
            scores.append([gap(z,y,gc,f,d).sum(),gap(z,clean,g,f,d).sum(),
                           gap(z,y,g,f,d).sum(),exact(y)])
        a = np.array(scores)
        print(first,'fresh reversals score, train, both, exact',
              (a<=1e-7).sum(0).tolist(),'minima',a.min(0).round(3).tolist(),flush=True)


if __name__=='__main__':
    prepare()
    for p in pairs():
        if p.seed in (5350501,5411503):
            start = process_time()
            examine(p,5481001 if p.seed==5350501 else 5481005,4)
            print('CPU',round(process_time()-start,3),flush=True)
