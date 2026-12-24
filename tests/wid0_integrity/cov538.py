# SPDX-License-Identifier: GPL-3.0-or-later
"""Exact real-input covariance at fixed fractional time, up to FIR truncation.
No whitening of receiver input or moving of gain training boundaries.
"""
import numpy as np
from scipy.linalg import cholesky_banded, lapack
from lock538 import generate, sample, parts, CASES, build

LOADS = (None,.1,.01,.001)
CHECK = range(5381101,5381117)


def response(h,pos,f,n):
    # h is the response to a real impulse at a zero-phase carrier sample.
    # A displacement q rotates its output by exp(-j omega q). Undo CFO and
    # integer carrier at each grid point to obtain a time-invariant kernel.
    j = np.arange(-33,513)
    omega = 2*np.pi*1800/9600
    u = pos%1
    kernel = ((1-u)*h[9600+j]+u*h[9601+j])*np.exp(1j*omega*j)
    times = pos+2*np.arange(n)
    undo = np.exp(2j*np.pi*f*times/9600+1j*omega*(np.floor(times)%16))
    return kernel,undo,times


def covariance(kernel):
    x = np.stack((kernel.real,kernel.imag))
    return np.array([x[:,k:]@x[:,:x.shape[1]-k].T for k in range(0,x.shape[1],2)])


def empirical(x,lags):
    a = np.stack([x.real,x.imag])
    return np.array([a[:,:,k:].reshape(2,-1)@a[:,:,:a.shape[2]-k].reshape(2,-1).T
                     /(x.shape[0]*(x.shape[1]-k)) for k in range(lags)])


def band(c,n):
    a = np.zeros((2*len(c),2*n),order='F')
    for k,r in enumerate(c):
        for i in range(2):
            for j in range(2):
                d = 2*k+i-j
                if d>=0:
                    a[d,j:2*n-d:2] = r[i,j]
    return a


def factor(a,load):
    if load is None:
        return None
    b = a.copy(order='F')
    b[0] += load*a[0].mean()
    return cholesky_banded(b,lower=True,overwrite_ab=True)


def solve(ch,x,transpose=False):
    if ch is None:
        return x
    y,info = lapack.dtbtrs(ch,x.T,uplo='L',trans='T' if transpose else 'N')
    assert info==0
    return y.T


def real(x,undo):
    return np.ascontiguousarray(x*undo).view('f8')


def check(inputs,h,independent):
    i,z,clean,obs,pos,f,scale,raw,phase,freq = inputs
    kernel,undo,times = response(h,pos,f,len(obs))
    observed = obs*undo/scale
    test = np.stack([sample(x,f,times) for x in independent])*undo
    # Direct convolution with the independently regenerated white sequence.
    pred = np.convolve(raw,kernel)[np.floor(times).astype(int)+33]
    err = np.max(abs(pred-observed))
    assert err<1e-8
    c = covariance(kernel)
    errors = [np.linalg.norm(empirical(x,17)-c[:17])/np.linalg.norm(c[:17])
              for x in (observed[None],test)]
    assert errors[1]<.06
    # Each loading gives a positive lower eigenvalue bound, and the
    # absolute block row sum bounds the largest eigenvalue from above.
    upper = (abs(c[0])+np.sum(abs(c[1:])+abs(c[1:].transpose(0,2,1)),0)).sum(1).max()
    a = band(c,len(obs))
    cond = 1+upper/(a[0].mean()*np.array(LOADS[1:]))
    # Report finite-sample errors separately for the draw and new streams.
    print('block',i,'max error',format(err,'.3g'),'cov err',np.round(errors,5),
          'cond upper',np.ceil(cond).astype(int),'power ratio',
          round(np.mean(abs(observed)**2)/np.trace(c[0]),4),flush=True)
    return a,undo,kernel,real(test,np.ones(len(obs)))


if __name__=='__main__':
    build()
    _,samples = generate(['impulse',*CHECK])
    for case in CASES:
        for inputs in parts(*case):
            a,_,_,_ = check(inputs,samples[0],samples[1:])
            for load in LOADS[1:]:
                ch = factor(a,load)
                assert np.isfinite(ch).all()
