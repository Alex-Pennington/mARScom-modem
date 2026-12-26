# SPDX-License-Identifier: GPL-3.0-or-later
"""Ablate block-diagonal covariance in training and scoring. Receiver
inputs only. Fit after removing the entire previous and next intervals
as guards. Omit no rivals. Use an integer-phase circular approximation.
"""
from functools import lru_cache
from scipy.linalg import toeplitz, solve_triangular
from freeze543 import generate, receiver, np
from decompose543 import load, reference, matrix
from smooth543 import times, closest
from support543 import sets


@lru_cache(maxsize=1)
def impulse():
    # Real passband noise through the nominal filter, mixer and SRRC.
    return generate(['impulse'])[1][0,9600-33:9600+513]


def whitening(n,f,loading):
    h = impulse()
    lags = np.arange(n)
    c = np.array([np.vdot(h[:len(h)-2*j],h[2*j:]) for j in lags])
    c *= np.exp(-2j*np.pi*f*lags/4800)
    cov = toeplitz(c/c[0].real)+loading*np.eye(n)
    w = solve_triangular(np.linalg.cholesky(cov),np.eye(n),lower=True)
    np.testing.assert_allclose(w@cov@w.conj().T,np.eye(n),atol=1e-9,rtol=0)
    return w


def frequency(s,i,rot):
    _,_,band,_,f = receiver(s,i)
    assert band==(450,2550)
    rate = np.angle(rot[1]*rot[0].conj())
    np.testing.assert_allclose(rot,rot[0]*np.exp(1j*rate*np.arange(len(rot))),atol=1e-10,rtol=0)
    return f-rate*4800/(2*np.pi)


def moments(z,words,f,loading):
    edges = np.clip(64*np.arange(41)-z.start,0,len(z.y[1]))
    assert 0<z.guard<=64 and np.diff(edges).min()>0
    basis = np.polynomial.legendre.legvander(times(z),2)
    filters = {n:whitening(n,f,loading) for n in set(np.diff(edges))}
    gram = np.empty((2,len(words)+1,40,7,7),complex)
    for start in range(0,len(words)+1,16):
        stop = min(start+16,len(words)+1)
        x = np.stack([matrix(z,words[k]) if k<len(words) else z.bank.mean(1).sum(0).T
                      for k in range(start,stop)])
        a = np.empty((len(x),len(basis),7),complex)
        a[:,:,:6] = (x[:,:,:,None]*basis[:,None,:]).reshape(len(x),len(basis),6)
        a[:,:,6] = z.y[1]
        for j,(lo,hi) in enumerate(zip(edges,edges[1:])):
            raw = a[:,lo:hi]
            for k,b in enumerate((raw,filters[hi-lo]@raw)):
                gram[k,start:stop,j] = b.conj().transpose(0,2,1)@b
    return gram


def losses(training,test):
    k = np.arange(40)
    keep = (abs(k[:,None]-k)>1).astype(float)
    train = (keep@training[:,:,:6,:].reshape(len(training),40,42)).reshape(-1,40,6,7)
    g = np.linalg.solve(train[...,:6],train[...,6:])
    shared = np.broadcast_to(g[-1:],g[:-1].shape)
    values = []
    for gain in (shared,g[:-1],(shared+g[:-1])/2):
        coef = np.concatenate((gain,-np.ones_like(gain[...,:1,:])),axis=-2)
        err = (coef.conj()*(test[:-1]@coef)).sum((-1,-2)).real
        assert err.min()>-1e-9
        values.append(1000*err/test[0,:,6,6].real.sum())
    return np.stack(values)


def audit(seed):
    z = load(seed)
    _,_,pools,words,_ = sets(z)
    f = frequency(z.s,z.i,z.rot)
    truth = reference(z.s,z.i)
    print(seed,len(words),round(float(f),4),flush=True)
    for loading in (.01,.001):
        gram = moments(z,words,f,loading)
        for train,test in ((0,0),(0,1),(1,0),(1,1)):
            if not (train or test) and loading==.001:
                continue
            row = []
            for v in losses(gram[train],gram[test]):
                j,_,_,gap = closest(v)
                rank = 1+int((v.sum(1)<v[words==truth].sum()-1e-7).sum()) if truth in words else None
                row.append((rank,int(words[j]^truth).bit_count(),round(float(gap),3)))
            print(loading,train,test,row,flush=True)


if __name__=='__main__':
    for seed in (5426024,5420605,5425041,5425008,5426002):
        audit(seed)
