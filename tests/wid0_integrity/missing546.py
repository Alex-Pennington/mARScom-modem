# SPDX-License-Identifier: GPL-3.0-or-later
"""Retrospective oracle on the one overlap546 list miss.
Compare each center winner to known truth, never for receiver selection.
"""
from dataclasses import replace
from deletion546 import (pairs, models, replay, prepare, generate, sample,
                         scores, paths, np, patch, reference, bits, margins)
from list514 import digits
from channel538 import bank, design


def run():
    prepare()
    p = next(r for r in pairs() if r.seed==5410501)
    assert p.block==4
    truth = reference(p.seed,p.block)
    raw,filtered = generate([5464003])
    _,_,sd,g,f,t = replay(p)
    scale = sd*10**.1
    noise = scale*sample(filtered[0],f,t)
    z,y,freq = next(models(p))
    rot = y/p.z.y[1]
    grid = (g[0,1]+noise[1])*rot
    with patch('bitrisk546.whitening',lambda n,*args:np.eye(n)):
        identity = scores(p,z,grid,freq,None)
    rivals = []
    for q in [identity,scores(p,z,grid,freq,None)]:
        w,d,s = paths(q,2)
        k = s.argmax()
        rival = int(w[k]@(1<<np.arange(40)))
        rivals.append(rival)
        gap = margins(q,bits(truth))
        assert gap[-1]<0
        digitgap = (q[np.arange(40),digits(bits(truth)[None])[0]]-q[np.arange(40),d[k]])
        print('errors',int(truth^rival).bit_count(),'truth in width two',truth in w@(1<<np.arange(40)),
              'full digit truth lead',round(digitgap.sum(),4),
              'truth wins after one score deletion',int((gap[:40]>1e-8).sum()))
    audio,_,_,clean,_,_ = replay(replace(p,before=rivals[0],after=rivals[1]))
    delta = audio[1:]-audio[0]
    raw_gap = ((delta**2).sum(1)-2*delta@raw[0,:delta.shape[1]]*scale)/(2*scale**2)
    d = clean[1:,1]-clean[0,1]
    gain = ((abs(d)**2).sum(1)-2*(d.conj()@noise[1]).real)
    print('exact channel truth advantage nats',raw_gap.round(4),
          'center unweighted per thousand',np.round(1000*gain/(abs(grid)**2).sum(),4))


    _,bank_grid,_,base,_,_ = bank(p.seed,p.block,truth,rivals[0],t[1,0],f,len(grid))
    np.testing.assert_allclose(base,g[0,1],atol=1e-8,rtol=0)
    np.testing.assert_allclose(design(np.array(rivals))@bank_grid,d,atol=1e-8,rtol=0)
    # Uniform mean centering eliminates the zero column at the true digit.
    arr = bank_grid.reshape(40,4,-1)
    mu = arr.mean(axis=1)
    centered = arr-mu[:,None]
    residual = noise[1]-mu.sum(0)
    cost = 2*(centered.conj()*residual).real-abs(centered)**2
    idx = np.arange(40)
    for label,q in [('all support',cost.sum(2)),
                    ('interval only',(cost*((z.start+np.arange(len(grid)))//64==idx[:,None])[:,None]).sum(2))]:
        w,_,v = paths(q,2)
        u = w@(1<<np.arange(40))
        val = design(np.array([truth,*rivals]))@q.ravel()
        print('exact template',label,'errors',int(int(u[v.argmax()])^truth).bit_count(),
              'truth listed',truth in u,'digit advantages per thousand',
              np.round(1000*(val[0]-val[1:])/(abs(grid)**2).sum(),4))


if __name__=='__main__':
    run()
