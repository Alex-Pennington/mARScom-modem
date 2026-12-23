# SPDX-License-Identifier: GPL-3.0-or-later
"""Replace lag prediction by a regularized inverse noise spectrum.
Freeze block 4 training only, 128 points, 50% overlap, 1% of mean
power floor. Require both discordant cases and three controls exact.
Measure residual correlation on the four disjoint noise draws.
"""
from cross513 import grid, first, second, cases, advances, templates, nulls, rms, np
from model512 import modes, words
from white512 import fit, apply

def whitener(x, floor=.01):
    width = 128
    windows = np.lib.stride_tricks.sliding_window_view(x,width,axis=1)[:,::width//2]
    psd = (abs(np.fft.fft(windows*np.hanning(width)))**2).mean(axis=(0,1))
    weights = 1/np.sqrt(psd/psd.mean()+floor)
    impulse = np.fft.fftshift(np.fft.ifft(weights))
    def whiten(y):
        n = y.shape[-1]
        size = n+width
        v = np.fft.ifft(np.fft.fft(y,size)*np.fft.fft(impulse,size))
        return v[...,width//2:width//2+n]
    return whiten

def rank(z,A,transform):
    # Same per-candidate ridge fit as model512. Return the fitted
    # gain coefficients as well for pairwise frequency diagnostics.
    y = transform(z.y[1])
    B = [transform(A*g) for g in modes(z)]
    h = words(z)[:-1]
    gram = np.empty((len(h),3,3),complex)
    for i,U in enumerate(B):
        for j in range(i+1):
            G = U.conj()@B[j].T
            gram[:,i,j] = ((h@G)*h).sum(1)
            if i!=j: gram[:,j,i] = gram[:,i,j].conj()
    b = np.stack([h@(U.conj()@y) for U in B],axis=1)
    penalty = 2*np.trace(gram,axis1=1,axis2=2).real.mean()/z.count
    gains = np.linalg.solve(gram+penalty*np.eye(3),b[:,:,None])[:,:,0]
    s = (b.conj()*gains).sum(1).real/np.vdot(y,y).real
    assert np.isfinite(s).all() and np.sum(s==s.max())==1
    return s,gains,penalty

def summary(z,s):
    exact = z.errors[:-1]==0
    gap = s[~exact].max()-s[exact].max()
    return [int((s>s[exact].max()).sum()),int(z.errors[s.argmax()]),round(float(gap),8)]

if __name__=='__main__':
    x = nulls(grid(first))[:8]
    whiten = whitener(x)
    for t,k in zip(cases,advances):
        z = grid(t)
        if t in (first,second):
            print('held-out RMS',rms(whiten(nulls(z)[8:])))
        s,_,_ = rank(z,templates(z,k),whiten)
        print(t,summary(z,s),flush=True)
