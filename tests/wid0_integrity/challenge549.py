# SPDX-License-Identifier: GPL-3.0-or-later
"""Falsification using pre-existing split winners, center runner-up and
input 35. This subset can reject but cannot certify the complete list.
"""
from alignment549 import anchors, corrected, np, Metric, encode, FLIP, reference
from conditioned549 import fit, precision, delete
from stability549 import cases, response_bank, coefficients, process_time, refits
from search548 import inputs


def shortlist(p,h,y):
    pool,q,held,pools = inputs(p,h,y)
    d = encode(pool)
    order = q[np.arange(40),d].sum(1).argsort()[::-1]
    pick = int(pool[order[0]])
    old = held[:,0][...,np.arange(40),d].sum(-1).argmax(-1)
    rivals = list(dict.fromkeys([pick^(1<<FLIP),*map(int,pool[old].ravel()),
                                 int(pool[order[1]])]))
    group = [pick]+[r for r in rivals if r!=pick]
    support = all(any(pick in part for part in pools[i::2]) for i in (0,1))
    full = []
    for z0,j in zip(h[0],(1,0,2)):
        scores,adv = refits(z0[0],y[j]*h[3],h[2],h[4])
        values = scores[:,np.arange(40),d]
        a = values[:,order[0]:order[0]+1]-values[:,order[1:]]
        omit = a[-1].sum(-1)[:,None]-a[-1]
        full.append([adv.min(),a.sum(-1).min(),omit.min()])
    return group,support,np.min(full,axis=0)


def challenge(z,y,f,rot,prior,side,words):
    m = Metric(z,side,f,rot)
    pr = precision(m)
    base = response_bank(z,np.arange(len(y)),True)
    wave = (coefficients(words)@base.reshape(121,-1)).reshape(len(words),len(y),2)
    residuals = []
    for x in wave:
        gain = fit(z,y,f,prior,side,x)
        residuals.append(y-(gain*x).sum(-1))
    rows = []
    for r in residuals[1:]:
        gap,v = delete(m,pr,np.stack([residuals[0],r],axis=1))
        rows.append([gap,*v.min(0),*(v<=1e-7).sum(0)])
    return rows


def run():
    cache = {}
    for n,p,h,y in cases():
        start = process_time()
        group,support,base = shortlist(p,h,y)
        print(n,'original support',support,'common/refit/deletion',base.round(3),flush=True)
        if not support or np.min(base)<=1e-7:
            print(n,'abstain before new screen',flush=True)
            continue
        if p.seed not in cache:
            a = anchors(p,h[0][0][0].lag)
            print('anchors',a.round(4).tolist(),flush=True)
            cache[p.seed] = corrected(p,h,*a[-1])
        bank,f,rot,prior = cache[p.seed]
        a = np.array([challenge(z,y[j]*rot,f,rot,prior,s,group)
                      for z,j in zip(bank,(1,0,2)) for s in (0,1)])
        truth = reference(p.seed,p.block)
        print(n,'errors',[(w^truth).bit_count() for w in group],
              'minimum by rival',a[:,:,:3].min(0).round(3).tolist(),
              'failures',np.column_stack([(a[:,:,0]<=1e-7).sum(0),
                                          a[:,:,3:].sum(0)]).astype(int).tolist(),
              'CPU',round(process_time()-start,3),flush=True)


if __name__=='__main__':
    run()
