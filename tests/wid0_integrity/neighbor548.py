# SPDX-License-Identifier: GPL-3.0-or-later
"""Audit every single-bit alternative to the blind center nomination.
Measure intrinsic split ambiguity independently of rival-list coverage.
"""
from search548 import (np, prepare, pairs, process_time, inputs, sample,
                       generate, replay, archive, reference, digits)


def neighbors(p,first):
    h = archive(p)
    _,_,sd,g,f,t = replay(p)
    draws = list(range(first,first+4))
    for n,wave in zip(draws,generate(draws)[1]):
        y = g[0]+sd*sample(wave,f,t)
        words,q,held,pools = inputs(p,h,y)
        d = digits((words[:,None]>>np.arange(40))&1)
        pick = int(words[q[np.arange(40),d].sum(1).argmax()])
        group = pick ^ np.r_[0,1<<np.arange(40)]
        d = digits((group[:,None]>>np.arange(40))&1)
        v = held[:,0][...,np.arange(40),d].sum(-1)
        lead = v[:,:,:1]-v[:,:,1:]
        joint = q[np.arange(40),d].sum(1)
        bad = np.flatnonzero((lead<=1e-7).any((0,1)))
        print(n,'errors',(pick^reference(p.seed,p.block)).bit_count(),
              'full min',round(joint[0]-joint[1:].max(),3),
              'split failures',int((lead.min(2)<=1e-7).sum()),
              'distinct losing flips',len(bad),
              'listed',sum(int(group[i+1] in words) for i in bad),flush=True)
        for i in bad:
            support = [any(group[i+1] in pool for pool in pools[k::2]) for k in (0,1)]
            coded = np.flatnonzero(d[0]!=d[i+1])
            print('flip',i,'support',support,'changed digits',coded.tolist(),
                  'minimum over timings by side',lead[:,:,i].min(0).round(3).tolist(),
                  'full lead',round(joint[0]-joint[i+1],3),flush=True)


if __name__=='__main__':
    prepare()
    for p in pairs():
        if p.seed in (5350501,5411503):
            start = process_time()
            neighbors(p,5481001 if p.seed==5350501 else 5481005)
            print('CPU',round(process_time()-start,3),flush=True)
