# SPDX-License-Identifier: GPL-3.0-or-later
"""Fixed-rival conditional oracle likelihood after native operator fix.

Known exact clean alternatives and fixed receiver lock: diagnostic upper
fidelity, not a receiver rule, not message error rates. No new messages.
"""
from dataclasses import replace
from time import process_time
import numpy as np
from scipy.special import ndtr
from scipy.linalg import cho_factor, cho_solve
from tangent552 import fixture, weight, models, replay, whiten
from midpoint551 import margin
from transfer554 import vector,complexvec
from realnoise554 import Noise
from channel542 import generate,sample

DRAWS=tuple(range(5541101,5541109))


def analyze(noise,idx,exact,y,L,sd,raw,base,cf,t,rot):
    a,b=exact[:,idx]
    d=vector(a-b)
    mid=(a+b)/2
    C=noise.cov(idx)
    C0=C-.0005*np.eye(len(C))
    v=cho_solve(cho_factor(C,lower=True),d)
    # Loaded real-noise likelihood contrast. The load is fixed from the
    # previous studies; variance uses the *unloaded* physical covariance.
    mu=np.dot(v,d)
    observed=2*np.dot(v,vector(y[idx]-mid))
    # Real white-noise adjoint, same fractional phase and rotations.
    w=complexvec(v).conj()*noise.phase[idx]
    positions=np.floor(noise.coords[idx]).astype(int)+33
    sparse=np.zeros(raw.shape[1],complex)
    sparse[positions]=w
    h=noise.kernel
    adj=np.convolve(sparse,h[::-1])[len(h)-1:len(h)-1+len(sparse)].real
    variance=noise.norm*np.dot(v,C0@v)
    np.testing.assert_allclose(variance,np.vdot(adj,adj).real,rtol=1e-9,atol=1e-9)
    sigma=2*sd*np.sqrt(variance)
    e=np.stack([sd*sample(b,cf,t)*rot for b in base])[:,idx]
    z=2*sd*(raw@adj)
    np.testing.assert_allclose(z,2*(np.stack([vector(row) for row in e])@v),atol=1e-7)
    errors=[int((mu+z<=0).sum()),int((-mu+z>=0).sum())]
    old=margin(whiten(L,y[idx]),whiten(L,exact[:,idx]))
    print('frozen exact / real exact margin',round(old,7),round(observed,7),
          'oracle mean/SD',round(mu/sigma,5),'observed/SD',round(observed/sigma,5),
          'conditional sign risk',float(ndtr(-mu/sigma)),
          'eight paired A/B errors',errors,flush=True)


def run():
    p,group,pool,z,y,f,rot,prior,scale,_,_=fixture()
    raw,base=generate(DRAWS)
    for rival,drop in [(int(pool[280]),10),(int(pool[280]),40),(group[2],12),(group[2],17)]:
        start=process_time()
        words=[group[0],rival]
        _,_,sd,g,cf,t=replay(replace(p,before=words[0],after=words[1]))
        exact=g[1:,0]*rot
        sd*=10**.1
        idx,L=weight(z,models(z,words)[1],f,prior,scale,1,drop)
        print((words[0]^words[1]).bit_count(),drop,flush=True)
        analyze(Noise(t[0],cf,rot),idx,exact,y,L,sd,raw,base,cf,t[0],rot)
        print('CPU',round(process_time()-start,3),flush=True)


if __name__=='__main__':
    run()
