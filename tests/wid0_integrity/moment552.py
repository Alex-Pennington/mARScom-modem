# SPDX-License-Identifier: GPL-3.0-or-later
"""Retrospective check of gain variation *inside* the receive filtering.
First and second temporal moments of the post-fading filter act on the
derivatives of the slow fading basis. Exact geometry only for diagnosis.
"""
import numpy as np
from scipy.signal import sosfilt
from scipy.interpolate import CubicSpline
from time import process_time
from dataclasses import replace
from passband533 import pulse, sections, FS
from phase537 import chips
from margin549 import encode
from kernel547 import features,times,design
from tangent552 import fixture,weight,project,models,replay,whiten,dissect
from drift_transfer552 import ORACLE
from alignment549 import BAND,read


def impulses(freq):
    t=np.arange(-32,33)/4
    b=.35
    h=np.ones_like(t)*(1-b+4*b/np.pi)
    u=t[t!=0]
    h[t!=0]=(np.sin(np.pi*(1-b)*u)+4*b*u*np.cos(np.pi*u*(1+b)))/(np.pi*u*(1-(4*b*u)**2))
    h/=np.linalg.norm(h)
    bp=sosfilt(sections(BAND),np.r_[1.,np.zeros(320)])
    bp=bp*np.exp(-2j*np.pi*(1800+freq)*np.arange(len(bp))/FS)
    rx=h*np.exp(-2j*np.pi*freq*np.arange(-32,33)/FS)
    base,peak=pulse(BAND,freq)
    q0=peak-32
    # The original pulse truncates the audio-band output at sample 320.
    bb=[np.convolve(h,bp*np.arange(len(bp))**k)[:321] for k in (0,1,2)]
    r=[rx*(np.arange(len(rx))-q0)**k for k in (0,1,2)]
    signals=np.stack([np.convolve(bb[0],r[0]),
                      np.convolve(bb[1],r[0])+np.convolve(bb[0],r[1]),
                      np.convolve(bb[2],r[0])+2*np.convolve(bb[1],r[1])+np.convolve(bb[0],r[2])])
    np.testing.assert_allclose(base,signals[0],atol=1e-13)
    # Verify first and second moments by explicit post-filter summation
    # for a single input chip, respecting the same truncation.
    brute=np.zeros_like(signals)
    ix=np.arange(len(rx))
    for i in range(len(h)):
        for j in range(321-i):
            q=j+ix-q0
            brute[:,i+j+ix]+=h[i]*bp[j]*rx*np.stack([q**k for k in (0,1,2)])
    np.testing.assert_allclose(brute,signals,atol=1e-10,rtol=1e-10)
    return signals,peak


def templates(p,z,words,j,ph,lag,drift):
    responses,peak=impulses(read(p.seed).frequency)
    coord=2*(z.start+np.arange(z.y.shape[1]))+peak+j-1+ph+drift*times(z)/2
    out=np.zeros((3,len(words),len(coord),2),complex)
    for q,word in enumerate(words):
        for i,symbols in enumerate(chips()[np.arange(40),encode([word])[0]]):
            tx=np.zeros(125,complex)
            tx[::4]=symbols
            for k,r in enumerate(responses):
                v=np.convolve(tx,r)
                sp=CubicSpline(np.arange(len(v)),v,extrapolate=False)
                for path in (0,1):
                    x=coord-128*i-lag*path
                    keep=(x>=0)&(x<=len(v)-1)
                    out[k,q,keep,path]+=sp(x[keep])
    return out


def design_moments(z,rows):
    t=times(z)
    f=features(t)
    dt=1e-4
    deriv=(features(t+dt)-features(t-dt))/(2*dt)/2560
    second=(features(t+dt)-2*f+features(t-dt))/dt**2/2560**2
    # g(t-q) = g(t)-q*g'(t)+q^2*g''(t)/2.
    a=np.stack([rows[0,:,:, :,None]*f[:,None,:],
                -rows[1,:,:, :,None]*deriv[:,None,:],
                .5*rows[2,:,:, :,None]*second[:,None,:]])
    return a.reshape(3,rows.shape[1],rows.shape[2],-1)


def run():
    p,group,pool,z,y,f,rot,prior,scale,ph,lag=fixture()
    for rival,drop in [(int(pool[280]),10),(group[2],12),(group[2],17)]:
        start=process_time()
        pair=[group[0],rival]
        exact=replay(replace(p,before=pair[0],after=pair[1]))[3][1:,0]*rot
        idx,L=weight(z,models(z,pair)[1],f,prior,scale,1,drop)
        phase,delay,drift=ORACLE[p.seed]
        rows=templates(p,z,pair,0,phase,delay,drift)
        matrices=design_moments(z,rows)
        np.testing.assert_allclose(matrices[0],np.stack([design(w,times(z)) for w in rows[0]]),atol=1e-13)
        clean=whiten(L,exact[:,idx]);obs=whiten(L,y[idx])
        for order in (0,1,2):
            X=matrices[:order+1].sum(0)
            A=np.stack([whiten(L,x[idx].T).T for x in X]).reshape(-1,X.shape[-1])
            fit,_,rank=project(A,clean.ravel())
            fit=fit.reshape(clean.shape)
            err=clean-fit
            print((pair[0]^pair[1]).bit_count(),drop,order,'rank',rank,
                  'pair/diff error',round(np.linalg.norm(err)**2,7),
                  round(np.linalg.norm(err[0]-err[1])**2,7),
                  'margin',dissect(obs,fit,clean).round(7),
                  'CPU',round(process_time()-start,3),flush=True)


if __name__=='__main__':
    run()
