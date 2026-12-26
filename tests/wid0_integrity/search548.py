# SPDX-License-Identifier: GPL-3.0-or-later
"""Does retaining only a previously observed rival understate split failures?
Reuse the eight 548 innovations. No new fades, receiver or admission changes.
"""
from unittest.mock import patch
from reversal548 import (pairs, archive, np, prepare, original, closed, stock,
                         reference, digits, process_time, predict, replay, sample,
                         generate, disputed)


def inputs(p,h,grid,archived=False):
    bank,_,f,rot,prior = h
    pools,_ = original(p,h,grid)
    extra,held = [],[]
    for (z,_,_),j in zip(bank,(1,0,2)):
        y = grid[j]*rot
        q,_ = predict(z,y,f,prior)
        if j==1:
            center = q
        extra.append(closed(q)[0])
        modes = []
        for previous_only in (False,True):
            def no_target(data,hz):
                return np.zeros_like(prior[0])
            # Remove only target training from the normal equations.
            if previous_only:
                with patch('kernel547.gram',no_target):
                    row = [predict(z,y,f,prior,side=i)[0] for i in (0,1)]
            else:
                row = [predict(z,y,f,prior,side=i)[0] for i in (0,1)]
            modes.append(row)
        held.append(modes)
    if archived:
        extra.append(np.array(stock.block(p.seed,p.block)[1]))
    return np.unique(np.concatenate(pools+extra)),center,np.array(held),pools


def wins(held,words,pick):
    d = digits((words[:,None]>>np.arange(40))&1)
    scores = held[...,np.arange(40),d].sum(-1)
    best = words[scores.argmax(-1)]
    return (best==pick).sum((0,2)),best


def compare(p,first):
    h = archive(p)
    pick,rival = disputed(p,h)
    fixed,_,held,_ = inputs(p,h,p.z.y,True)
    print(p.seed,'archive split wins with/without target training',
          wins(held,fixed,pick)[0].tolist(),flush=True)
    _,_,sd,g,f,t = replay(p)
    data = generate(list(range(first,first+4)))[1]
    for n,wave in enumerate(data,first):
        y = g[0]+sd*sample(wave,f,t)
        fresh,q,held,pools = inputs(p,h,y)
        d = digits((fresh[:,None]>>np.arange(40))&1)
        choice = int(fresh[q[np.arange(40),d].sum(1).argmax()])
        # The fixed comparisons measure sensitivity to rival count.
        # Only the fresh comparison generates its own nomination.
        a,_ = wins(held,np.array([pick,rival]),pick)
        b,_ = wins(held,fixed,pick)
        c,leaders = wins(held,fresh,choice)
        support = [any(choice in pool for pool in pools[i::2]) for i in (0,1)]
        truth = reference(p.seed,p.block)
        assert pick==truth
        print(n,'full errors',(truth^choice).bit_count(),'original',support,
              'fixed pair, archived union, rebuilt',a.tolist(),b.tolist(),c.tolist(),
              'wrong held-out winners',[(leaders[:,i]!=truth).sum().item()
                                        for i in (0,1)],flush=True)


if __name__=='__main__':
    prepare()
    for p in pairs():
        if p.seed in (5350501,5411503):
            start = process_time()
            compare(p,5481001 if p.seed==5350501 else 5481005)
            print('CPU',round(process_time()-start,3),flush=True)
