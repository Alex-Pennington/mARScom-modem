# SPDX-License-Identifier: GPL-3.0-or-later
"""Estimate continuous delay and sample phase using two earlier agreed
words. Hold carrier, timing grid and disputed alternatives fixed. Diagnose
the effect on the candidate-specific fit with no reference in estimation.
"""
from unittest.mock import patch
from scipy.optimize import minimize
from phase537 import response, chips, shifted, trace, passes, read, root, grid, times
from kernel547 import previous
from margin549 import (np, Metric, TRIAL, FLIP, prepare, pairs, archive, replay,
                       generate, sample, nominate, encode, models, reference)
from conditioned549 import fit, precision, delete

BAND = (450,2550)


def anchors(p,lag):
    tau = trace(p.seed,None)
    carrier = read(p.seed).frequency
    obs = []
    for i in (p.block-2,p.block-1):
        base = passes(p.seed,i,root,'stock')
        assert len(set(base))==1
        z = grid(p.seed,i,root,'stock')
        seq = chips()[np.arange(40),encode([base[0]])[0]].ravel()
        func = response(seq,BAND,carrier)
        k = np.arange(len(z.y[1]))+z.start
        keep = (k>=128)&(k<2432)
        coord = 2*k[keep]+tau[i]-tau[p.block]
        basis = np.polynomial.legendre.legvander(times(z)[keep],2)
        obs.append((func,coord,basis,z.y[1,keep]))

    def cost(params,records):
        phase,d = params
        v = 0.
        for func,coord,basis,y in records:
            x = func(coord[:,None]+phase-np.array([0,d]))
            a = (basis[:,None,:]*x[:,:,None]).reshape(len(y),6)
            err = y-a@np.linalg.lstsq(a,y,rcond=None)[0]
            v += np.vdot(err,err).real
        return v
    results = []
    for rows in ([obs[0]],[obs[1]],obs):
        sol = minimize(cost,[0.,lag],args=(rows,),method='L-BFGS-B',
                       bounds=[(-2.,2.),(lag-2.,lag+2.)])
        assert sol.success and abs(sol.x[0])<1.999 and abs(sol.x[1]-lag)<1.999
        results.append(sol.x)
    return np.array(results)


def corrected(p,h,phase,lag):
    _,_,f,rot,_ = h
    carrier = read(p.seed).frequency
    corrected_bank = [shifted(p.z,BAND,carrier,lag,phase+j-1) for j in (1,0,2)]
    # Apply the identical phase reference on the prior and current word.
    def earlier(z,b,c,d,s):
        return shifted(z,b,c,d,s+phase)
    with patch('kernel547.shifted',earlier):
        prior = previous(p,corrected_bank[0],f)
    return corrected_bank,f,rot,prior


def own(z,y,f,rot,prior,side,words):
    m = Metric(z,side,f,rot)
    x = models(z,words)[1]
    gains = np.stack([fit(z,y,f,prior,side,u) for u in x],axis=1)
    r = y-(x[None]*gains).sum(-1)
    gap,v = delete(m,precision(m),r)
    return [gap,*v.min(0),*(v<=1e-7).sum(0)]


def evaluate():
    prepare()
    p = next(p for p in pairs() if p.seed==TRIAL)
    h = archive(p)
    lag = h[0][0][0].lag
    estimates = anchors(p,lag)
    print('preamble lag',lag,'phase and lag by previous word, pooled',
          estimates.round(4).tolist(),flush=True)
    phase,d = estimates[-1]
    _,_,sd,g,f,t = replay(p)
    target = g[0]+sd*sample(generate([5481007])[1][0],f,t)
    pick = nominate(p,h,target)[0]
    words = [pick,pick^(1<<FLIP)]
    for label,ph,delay in [('phase',phase,lag),('lag',0.,d),('both',phase,d)]:
        bank,freq,rot,prior = corrected(p,h,ph,delay)
        values = [own(z,target[j]*rot,freq,rot,prior,side,words)
                  for z,j in zip(bank,(1,0,2)) for side in (0,1)]
        print(label,np.round(values,3).tolist(),flush=True)
    print('nomination error',(pick^reference(p.seed,p.block)).bit_count())


if __name__=='__main__':
    evaluate()
