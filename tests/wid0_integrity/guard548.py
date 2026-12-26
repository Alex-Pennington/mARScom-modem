# SPDX-License-Identifier: GPL-3.0-or-later
"""Falsify shared-gain support on the original conditional words.
Score only within an excluded interval. Do not count mapped evidence as
original family support or propose delivery from these word diagnostics.
"""
from unittest.mock import patch
from prune548 import (fixtures, np, predict, closed, original, reference, digits,
                      process_time, prepare, pairs, archive)
from cross548 import transfer
from null547 import refits


def cropped(z,y,g):
    # g: draws by samples by paths, zeros on unused rows in split tests.
    # Use raw interval scores to avoid amplifying native template mismatch.
    k = (z.start+np.arange(len(y)))//64
    mean = z.bank.mean(1)
    common = mean.sum(0).T
    out = np.zeros((len(g),40,4))
    for j in range(40):
        take = k==j
        x = (z.bank[j]-mean[j]).transpose(0,2,1)[:,take]+common[take]
        err = y[take]-np.einsum('itp,dtp->dit',x,g[:,take])
        out[:,j] = -(abs(err)**2).sum(2)
    return out


def fits(z,y,f,prior):
    # Reuse exactly the 547 guard masks and covariance training.
    log = []
    calc = np.einsum
    def capture(expr,*args,**kw):
        a = calc(expr,*args,**kw)
        if expr=='ti,dpi->dtp':
            log.append(a)
        return a
    with patch.object(np,'einsum',capture):
        q,adv = refits(z,y,f,prior)
    assert len(log)==40
    gains = np.concatenate(log,axis=1)
    base,g = predict(z,y,f,prior)
    np.testing.assert_allclose(gains[-1],g,atol=1e-9,rtol=1e-9)
    np.testing.assert_allclose(q[-1],base,atol=1e-7,rtol=1e-9)
    return gains,base,adv


def split(z,native,y,f,prior,t):
    out = []
    for side in (0,1):
        q,g = predict(z,y,f,prior,side=side)
        assert not np.any(g[np.arange(len(y))//96%2==side])
        out.append([cropped(native,y,(g@t)[None])[0],
                    cropped(z,y,g[None])[0],q])
    return np.array(out)


def guard(n,p,h,grid,null):
    bank,old,f,rot,prior = h
    original_lists,_ = original(p,h,grid)
    proposals = list(original_lists)
    records,held,nominees,advantages = [],[],[],[]
    for j,(z,_,_) in zip((1,0,2),bank):
        y = grid[j]*rot
        g,q,a = fits(z,y,f,prior)
        advantages.append(a)
        t = transfer(z,p.z)
        held.append(split(z,p.z,y,f,prior,t))
        tables = np.array([cropped(p.z,y,g@t),cropped(z,y,g)])
        tables[:,np.arange(40),np.arange(40)] = 0.
        records.extend(tables)
        proposals.extend(closed(row[-1])[0] for row in tables)
        nominees.append(closed(q)[0])
        if j==1:
            center = q
    union = np.unique(np.concatenate(proposals+nominees))
    d = digits((union[:,None]>>np.arange(40))&1)
    k = center[np.arange(40),d].sum(1).argmax()
    word = int(union[k])
    support = [any(word in pool for pool in original_lists[i::2]) for i in (0,1)]
    mapped = [word in pool for pool in proposals[8:]]
    print(n,'pool',len(union),'original',support,'mapped',mapped,
          'positive common',bool(np.min(advantages)>0),flush=True)
    other = np.arange(len(union))!=k
    rival = []
    counts = []
    for row in records:
        values = row[-1,np.arange(40),d]
        gap = values[k]-values[other]
        totals = gap.sum(1)
        rival.append(np.flatnonzero(other)[totals.argmin()])
        nested = row[:40,np.arange(40),d].sum(2)
        failures = (nested[:,k]-nested[:,other].max(1)<=1e-7).sum()
        counts.append([int(totals.min()<=1e-7),
                       int(((totals[:,None]-gap).min(0)<=1e-7).sum()),
                       int(failures)])
    v = np.array(held)[...,np.arange(40),d].sum(-1)
    worst = v[...,k]-v[...,other].max(-1)
    near = np.array([v[j,:,i,k]-v[j,:,i,rival[2*j+i]]
                     for j in range(3) for i in range(2)])
    print('nominal, deletion, refit failures',counts,
          'split wins vs nearest',int((near>1e-7).sum()),'/12',
          'vs all', (worst>1e-7).sum((0,1)).tolist(),'/6',flush=True)
    print('errors',None if null else (word^reference(p.seed,4)).bit_count(),flush=True)


def archived():
    for p in pairs():
        if not p.delivered:
            continue
        h = archive(p)
        if h is None:
            print(p.seed,'no history')
            continue
        bank,_,f,rot,prior = h
        d = digits((np.array([p.before,p.after])[:,None]>>np.arange(40))&1)
        val = np.array([split(z,p.z,p.z.y[j]*rot,f,prior,transfer(z,p.z))
                        for (z,_,_),j in zip(bank,(1,0,2))])
        v = val[...,np.arange(40),d].sum(-1)
        sign = np.sign(p.errors()[0]-p.errors()[1])
        gap = (v[...,1]-v[...,0])*sign
        print(p.seed,p.errors(),'correct directions of six',
              (gap>1e-7).sum((0,1)).tolist(),'center',gap[0].round(3).tolist(),flush=True)


if __name__=='__main__':
    for n,p,h,signal,noise in fixtures():
        start = process_time()
        null = n==5472003
        guard(n,p,h,noise if null else signal+noise,null)
        print('CPU',round(process_time()-start,3),flush=True)
    archived()
