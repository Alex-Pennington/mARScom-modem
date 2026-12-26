# SPDX-License-Identifier: GPL-3.0-or-later
"""Falsify sufficiency of three-timing agreement on fresh fixed-entry noise.
Five complete archived locks, two draws per lock, paired noise-only controls.
No message, suffix, gating or acquisition experiment. Do not pool with #39.
"""
from admission546 import (pairs, models, scores, patch, np, bits, reference, paths)
from geometry546 import replay, prepare, generate, sample


def pick(q):
    w,_,v = paths(q,width=1)
    return w[v.argmax()]


def predictions(p,bank,grid):
    rows = []
    for j,(z,y,f) in zip([1,0,2],bank):
        rot = y/p.z.y[j]
        np.testing.assert_allclose(abs(rot),1,rtol=0,atol=1e-11)
        x = grid[j]*rot
        q = scores(p,z,x,f,None)
        with patch('bitrisk546.whitening',lambda n,*args:np.eye(n)):
            raw = scores(p,z,x,f,None)
        rows.append([pick(raw),pick(q)])
    return np.array(rows)


def run():
    prepare()
    seeds = [4806902,5350501,5410501,5411503,5420505]
    for p in pairs():
        if not p.delivered:
            continue
        bank = list(models(p))
        _,_,sd,g,f,t = replay(p)
        first = 5462001+2*seeds.index(p.seed)
        for k,noise in enumerate(generate([first,first+1])[1]):
            # Same filtered white draw, nominal and +2 dB noise.
            null = sd*sample(noise,f,t)
            for label,grid in (('nominal',g[0]+null),('stress',g[0]+null*10**.1),('null',null)):
                w = predictions(p,bank,grid)
                agreed = (w==w[:1]).all((0,2))
                print(p.seed,first+k,label,'raw and weighted agreement',agreed.astype(int).tolist(),
                      'bit errors',None if label=='null' else
                      (w!=bits(reference(p.seed,p.block))).sum(2).T.tolist(),flush=True)


if __name__=='__main__':
    run()
