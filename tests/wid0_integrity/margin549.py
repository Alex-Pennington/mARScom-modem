# SPDX-License-Identifier: GPL-3.0-or-later
"""Fixed-lock decomposition of the input-35 alternative. Offline only.
Positive margin favors the receiver's full-word nomination. Truth and
noiseless waveforms are used solely for retrospective attribution.
"""
from dataclasses import replace
from functools import lru_cache
from time import process_time
import numpy as np
from scipy.linalg import cholesky_banded, cho_solve_banded
from covariance546 import response, covariance, band, subset, real, LOAD
from kernel547 import white, trace
from search548 import prepare, pairs, archive, inputs, replay, generate, sample, digits, reference
from reversal548 import predict

DRAWS = (5481005,5481006,5481007,5481008)
TRIAL = 5411503
FLIP = 35


def encode(words):
    return digits((np.asarray(words)[:,None]>>np.arange(40))&1)


def nominate(p,h,grid):
    words,q,held,pools = inputs(p,h,grid)
    d = encode(words)
    pick = int(words[q[np.arange(40),d].sum(1).argmax()])
    return pick,words,held[:,0],pools


def models(z,words):
    # Compare mean-plus-local-digit scoring with full superposition.
    d = encode(words)
    k = (np.arange(len(z.y[1]))+z.start)//64
    avg = z.bank.mean(1)
    local = np.zeros((len(d),len(k),2),complex)
    whole = np.zeros_like(local)
    for i in range(40):
        x = z.bank[i,d[:,i]].transpose(0,2,1)
        whole += x
        local[:,k==i] = (x-avg[i].T)[:,k==i]
    return local+avg.sum(0).T,whole


@lru_cache(None)
def impulse():
    return generate(['impulse'])[1][0]


def compact(a):
    # Remove only rows that are identically zero after subsampling.
    return np.asfortranarray(a[:1+np.flatnonzero(np.any(a!=0,axis=1))[-1]])


class Metric:
    """Apply precision on scored samples only. Avoid whitening before masking."""
    def __init__(self,z,side,f,rot,pos=None,carrier=None):
        n = len(rot)
        mask = np.arange(n)//96%2!=side
        self.idx = np.flatnonzero(mask)
        self.group = (self.idx+z.start)//64
        self.blocks = []
        for i in np.unique(self.group):
            take = np.flatnonzero(self.group==i)
            assert np.all(np.diff(self.idx[take])==1)
            w = white(len(take),f)
            self.blocks.append((take,w.conj().T@w))
        # Same integer-phase complex stationary noise model as white(),
        # now restricted jointly to all test samples, including gaps.
        h = impulse()[9600-33:9600+513]
        c = np.correlate(h,h,'full')[len(h)-1::2]
        c = c/c[0].real*np.exp(-2j*np.pi*f*np.arange(len(c))/4800)
        a = np.zeros((len(c),len(self.idx)),complex)
        for lag in range(len(c)):
            delta = self.idx[lag:]-self.idx[:len(self.idx)-lag]
            a[lag,:len(delta)] = np.r_[c,0][np.minimum(delta,len(c))]
        a[0] += LOAD
        self.ch = cholesky_banded(compact(a),lower=True)
        if pos is None:
            return
        # Diagnostic upper-fidelity noise model, with recovered fractional
        # phase and the real input's two-component covariance.
        kernel,undo,_ = response(impulse(),pos,carrier,n)
        b = subset(band(covariance(kernel),n),self.idx)
        b /= b[0].mean()
        b[0] += LOAD
        self.real_ch = cholesky_banded(compact(b),lower=True)
        self.undo = (undo/rot)[mask]

    def apply(self,mode,x):
        a = x[...,self.idx]
        if mode=='block':
            out = np.zeros_like(a)
            for take,m in self.blocks:
                out[...,take] = a[...,take]@m.T
            return out
        if mode=='joint':
            return cho_solve_banded((self.ch,True),a.T).T
        assert mode=='real'
        r = real(a,self.undo)
        y = cho_solve_banded((self.real_ch,True),r.T).T
        return np.ascontiguousarray(y).view(complex)/self.undo

    def parts(self,mode,clean,noise,exact,fit0,fit1):
        # q(A)-q(B) = 2 Re[(A-B)* P (y-(A+B)/2)].
        # Allocate cross-interval terms by the sample of the difference.
        delta = np.stack([x[0]-x[1] for x in (exact,fit0,fit1)])
        center = np.stack([x.mean(0) for x in (exact,fit0,fit1)])
        p = self.apply(mode,np.vstack([clean-center,noise]))
        d = delta[:,self.idx].conj()
        bare = 2*(d*p[:3]).real
        noise_term = 2*(d*p[3]).real
        # Distance under the noiseless fit, deterministic template error,
        # noise in the fit, score noise, train-by-score interaction.
        dist = (d[1]*self.apply(mode,delta[1:2])[0]).real
        rows = [dist,bare[1]-dist,bare[2]-bare[1],noise_term[1],
                noise_term[2]-noise_term[1],bare[0],noise_term[0]]
        out = np.array([np.bincount(self.group,x,minlength=40) for x in rows])
        resid = clean+noise-fit1
        direct = (resid[:,self.idx].conj()*self.apply(mode,resid)).real.sum(1)
        np.testing.assert_allclose(out[:5].sum(),direct[1]-direct[0],atol=1e-7)
        return out


def audit():
    prepare()
    p = next(p for p in pairs() if p.seed==TRIAL)
    assert p.block==5
    h = archive(p)
    bank,_,freq,rot,prior = h
    _,_,sd,g,f,t = replay(p)
    waves = generate(DRAWS)[1]
    grids = [g[0]+sd*sample(w,f,t) for w in waves]
    nominations = [nominate(p,h,y) for y in grids]
    assert len(set(x[0] for x in nominations))==1
    pick = nominations[0][0]
    alt = pick^(1<<FLIP)
    assert pick==reference(p.seed,p.block)
    _,_,_,signals,_,_ = replay(replace(p,before=pick,after=alt))
    np.testing.assert_allclose(signals[1],g[0],atol=1e-9,rtol=0)
    d = encode([pick,alt])
    changed = np.flatnonzero(d[0]!=d[1])
    print('digits',changed,'carrier',f,'history',freq,'phase',t[1,0]%1,
          'tau',trace(p.seed,None)[p.block],flush=True)
    start = process_time()
    for ix,(j,(z,_,_)) in enumerate(zip((1,0,2),bank)):
        clean = g[0,j]*rot
        exact = signals[1:,j]*rot
        templates = models(z,[pick,alt])
        for side in (0,1):
            metric = Metric(z,side,freq,rot,t[j,0],f)
            gc = predict(z,clean,freq,prior,side=side)[1]
            for n,grid,(_,_,held,_) in zip(DRAWS,grids,nominations):
                y = grid[j]*rot
                _,gn = predict(z,y,freq,prior,side=side)
                ref = held[ix,side][np.arange(40),d]
                result = []
                for form,x in enumerate(templates):
                    a,b = [(x*gains).sum(2) for gains in (gc,gn)]
                    for mode in ('block','joint','real'):
                        v = metric.parts(mode,clean,y-clean,exact,a,b)
                        if form==0 and mode=='block':
                            np.testing.assert_allclose(v[:5].sum(0),ref[0]-ref[1],
                                                       rtol=0,atol=1e-7)
                        if form==0 and mode=='block':
                            print(n,j,side,'components',v.sum(1).round(4).tolist())
                        if n==5481007 and ix==0 and side==0 and form==0:
                            print(mode,'components',v.sum(1).round(4).tolist(),
                                  'digit totals',v[:5,changed].sum(0).round(3).tolist())
                            if mode=='block':
                                print('per-digit decomposition',v[:5,changed].T.round(3).tolist())
                        result.append(v[:5].sum())
                print(n,j,side,'scores',np.round(result+[v[5:].sum()],4).tolist(),flush=True)
    print('CPU excluding setup',round(process_time()-start,3))


if __name__=='__main__':
    audit()
