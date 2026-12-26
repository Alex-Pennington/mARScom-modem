# SPDX-License-Identifier: GPL-3.0-or-later
"""Do the two disputed words omit a stronger third alternative?
Nominate without labels. Keep proposal support and holdout gates.
Compare to both native alternatives and to all contenders separately.
"""
from guard548 import (np, pairs, archive, original, closed, digits,
                      reference, split, transfer, process_time, prepare)
from scan544 import eligibility, root, json, stock, receiver, propose
from null547 import refits


def inspect(p,h):
    bank,_,f,rot,prior = h
    pools,_ = original(p,h,p.z.y)
    rows,held,extra = [],[],[]
    for (z,_,_),j in zip(bank,(1,0,2)):
        y = p.z.y[j]*rot
        # Original 547 whitened interval rule and nested refits.
        scores,adv = refits(z,y,f,prior)
        assert np.min(adv)>0
        rows.append(scores)
        held.append(split(z,p.z,y,f,prior,transfer(z,p.z))[:,2])
        extra.append(closed(scores[-1])[0])
    native = np.array(stock.block(p.seed,p.block)[1])
    assert list(native[1:])==[p.before,p.after]
    union = np.unique(np.concatenate(pools+extra+[native]))
    d = digits((union[:,None]>>np.arange(40))&1)
    v = np.array(rows)[...,np.arange(40),d]
    k = v[0,-1].sum(1).argmax()
    w = int(union[k])
    support = [any(w in pool for pool in pools[i::2]) for i in (0,1)]
    other = np.arange(len(union))!=k
    gap = v[:,:,k:k+1]-v[:,:,other]
    nominal = gap[:,-1].sum(2)
    deletion = nominal[:,:,None]-gap[:,-1]
    nested = gap[:,:40].sum(3)
    test = np.array(held)[...,np.arange(40),d].sum(3)
    delta = test[:,:,k:k+1]-test
    rivals = (union[:,None]==native).any(1)&other
    failures = (delta[:,:,other].min(2)<=1e-7)
    best = union[test.argmax(2)]
    record = json.loads((root/str(p.seed)/'receiver').read_text())[4][0]
    stage,i = eligibility(p.seed,record)
    if i is not None:
        z,base,band,lag,hz = receiver(p.seed,i)
        old,why = propose(z,base,lambda:(band,lag,hz))
        def quality(x):
            return stock.fit(z,stock.matrix(z,x)).max()
        margin = quality(w)-max(quality(x) for x in base if x!=w)
        print('prior decision',why,'same',old==w,'native lead per thousand',
              round(1000*margin,6),flush=True)
    for j in range(2):
        leaders = set(best[:,j])
        support_rival = [[any(x in pool for pool in pools[r::2]) for r in (0,1)]
                         for x in sorted(leaders) if x!=w]
        print('train side',j,'distinct leaders',len(leaders),
              'other leader support',support_rival,flush=True)
    print(p.seed,(stage,i),'support',support,'union',len(union),
          'minimum nominal/delete/refit',np.round([nominal.min(),deletion.min(),
          nested.min()],3),'split wins vs native',
          int((delta[:,:,rivals].min(2)>1e-7).sum()),'vs union',
          int((~failures).sum()),flush=True)
    # Only now attach labels. Never substitute the reference.
    truth = reference(p.seed,p.block)
    print('errors before, after, picked',*p.errors(),(truth^w).bit_count(),
          'split leader errors',[[int(x^truth).bit_count() for x in r] for r in best],
          'native margins',delta[:,:,rivals].round(2).tolist(),flush=True)


if __name__=='__main__':
    prepare()
    for p in pairs():
        if not p.delivered:
            continue
        start = process_time()
        h = archive(p)
        if h is not None:
            inspect(p,h)
        else:
            print(p.seed,'insufficient history')
        print('CPU',round(process_time()-start,3),flush=True)
