# SPDX-License-Identifier: GPL-3.0-or-later
"""Frozen-list covariance test. Diagnostic labels never enter a live receiver."""
import numpy as np
from time import process_time
from lock538 import build, generate, parts, models, CASES, root
from cov538 import LOADS, CHECK, check, solve, factor, real
from refit536 import digits, fit, held, word, unpack


def design(words):
    encoded = digits((words[:,None]>>np.arange(40))&1)
    x = np.zeros((len(words),160))
    x[np.arange(len(words))[:,None],4*np.arange(40)+encoded] = 1
    return x


def contrast(delta,ch,kernel,scale):
    # Compute the contrast's input white-noise vector by the adjoint
    # FIR. Check its norm by the Cholesky identity including loading.
    v = solve(ch,delta[None],True)[0]
    taps = np.zeros(len(v))
    taps[::2] = v[::2]
    series = np.convolve(taps,kernel.real[::-1])
    taps[::2] = v[1::2]
    series += np.convolve(taps,kernel.imag[::-1])
    return 2*scale*np.linalg.norm(series),v


def evaluate(m,original,prior,truth,clean,noise,scale,undo,kernel,test,a):
    words = np.unique(np.r_[original,truth])
    j = np.searchsorted(words,truth)
    rows = design(words)
    y = real(np.stack([clean,noise]),undo)
    gains = [held(m,4)[:,1]]
    m.y = np.stack([clean,clean+.5*noise,clean+noise])
    gains.insert(0,fit(m,truth,4)[:,0])
    # Separate oracle truth training and frozen ordinary noisy shared gains.
    rivals = {}
    for load in LOADS:
        ch = factor(a,load)
        obs = solve(ch,y)
        for label,g in zip(('oracle','shared'),gains):
            bank = real((m.bank*g).sum(2).reshape(160,-1),undo)
            x = solve(ch,bank)
            dif = rows-rows[j]
            # Gap = ||observation-rival||^2 - ||observation-truth||^2.
            bias = obs[0]-rows[j]@x
            intercept = ((dif@(x@x.T))*dif).sum(1)-2*dif@(x@bias)
            slope = -2*dif@(x@obs[1])
            gap = intercept+slope
            if load is None:
                if label=='shared':
                    gap0 = gap[np.searchsorted(words,original)]
                    np.testing.assert_allclose((gap0-gap0[0])/np.linalg.norm(obs.sum(0))**2,
                                               prior[0]-prior,atol=1e-10,rtol=0)
                rivals[label] = np.argmin(np.where(words==truth,np.inf,gap))
            k = rivals[label]
            best = gap.argmin()
            ranks = [1+int((intercept+u*slope < -1e-8).sum()) for u in (0,.5,1)]
            d = dif[k]@x
            sd,v = contrast(d,ch,kernel,scale)
            reg = (load or 0)*a[0].mean()
            if ch is not None:
                np.testing.assert_allclose((sd/(2*scale))**2+reg*(v@v),d@d,rtol=1e-9)
            np.testing.assert_allclose(gap[k],np.linalg.norm(bias+obs[1]-d)**2-
                                       np.linalg.norm(bias+obs[1])**2,atol=1e-8,rtol=0)
            crossing = -intercept[k]/slope[k] if slope[k]<0<intercept[k] else None
            # For oracle only, replay 16 independent filtered noise vectors
            # on identical clean samples at frozen lock, list and training.
            counts = '-'
            if label=='oracle':
                other = intercept[:,None]-2*scale*dif@(x@solve(ch,test).T)
                counts = [int((other.min(0)<-1e-8).sum()),int((other[k]<-1e-8).sum())]
            print(label,load,ranks,'winner bits',int(words[best]^truth).bit_count(),
                  'fixed rival bits',int(words[k]^truth).bit_count(),
                  'cross',round(float(crossing),5) if crossing is not None else '-',
                  'clean gap, noise, ideal in SD',
                  np.round([intercept[k]/sd,slope[k]/sd,(d@d)/sd],3),
                  'misses',counts,flush=True)


def main():
    build()
    _,samples = generate(['impulse',*CHECK])
    for case in CASES:
        s = case[0]
        ref = unpack((root/str(s)/'reference').read_text())
        for data in parts(*case):
            i,z,clean,noise,pos,f,scale,raw,phase,freq = data
            truth = word(ref[40*i:40*(i+1)])
            a,undo,kernel,test = check(data,samples[0],samples[1:])
            for side,(m,words,prior) in enumerate(models(s,i,z,phase,freq)):
                print('case',s,i,side,len(words),truth in words,flush=True)
                start = process_time()
                evaluate(m,words,prior,truth,clean,noise,scale,undo,kernel,test,a)
                print('cpu',round(process_time()-start,3),flush=True)


if __name__=='__main__':
    main()
