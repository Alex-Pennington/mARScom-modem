# SPDX-License-Identifier: GPL-3.0-or-later
"""Compare common quadratic gain with per-word quadratic elimination."""
import numpy as np
from clean526 import cases,inputs,gainfit,templates,scores,ranks
from audit525 import matrix,read,root


def basis(t):
    return np.polynomial.legendre.legvander(t,2)


def profile(z,w,y):
    # Minimize waveform residual over three complex coefficients per word.
    V=basis((np.arange(y.shape[-1])+z.start+.5)/1280-1)
    pairs=(V[:,:,None]*V[:,None,:]).reshape(len(V),9)
    out=[]
    for j in range(0,len(w),128):
        x=templates(z,w[j:j+128])
        gram=((abs(x)**2)@pairs).reshape(len(x),3,3)
        rhs=(x.conj()@(V[:,None,:]*y.T[:,:,None]).reshape(len(V),-1)).reshape(len(x),len(y),3)
        coef=np.linalg.solve(gram,rhs.transpose(0,2,1))
        out.append((rhs.conj()*coef.transpose(0,2,1)).sum(2).real.T)
    score=np.concatenate(out,axis=1)
    for i,k in enumerate(score.argmax(1)):
        A=matrix(z,w[k])[:,0,None]*V
        fit=A@np.linalg.lstsq(A,y[i],rcond=None)[0]
        np.testing.assert_allclose(score[i,k],np.vdot(fit,fit).real,rtol=1e-10)
    return score


def trend(g):
    V=basis((np.arange(40)+.5)/20-1)
    return (V@np.linalg.lstsq(V,g.T,rcond=None)[0]).T


def check(seed,index):
    z,w,y,_=inputs(seed,index)
    g=np.stack([gainfit(z,row) for row in y])
    print(seed,'seed order original then four fresh')
    for name,train in [('raw',g),('common',trend(g))]:
        a=scores(z,w,train,y)
        r,e=ranks(z,w,a)
        print(name,'original',r[:2,:2].flatten(),e[:2,:2].flatten(),
              'fresh rank',r.diagonal()[2:],'fresh errors',e.diagonal()[2:],
              'disjoint',r[[2,4],[3,5]],'disjoint errors',e[[2,4],[3,5]],
              'gain distortion',np.round(np.linalg.norm(train[1:]-g[0],axis=1)/np.linalg.norm(g[0]),3))
    r,e=ranks(z,w,profile(z,w,y))
    print('profile clean then original then fresh',r,e,flush=True)


def extra():
    for p in sorted(root.glob('*.*.3')):
        seed,index=map(int,p.name.split('.')[:2])
        if (seed,index) in cases:
            continue
        z=read(seed,index)
        w=np.unique(z.ranked[:,0].astype(np.int64))
        y=z.y[1:2]
        s=profile(z,w,y)[0]
        top=w[s.argmax()]
        print(seed,index,'reference available',z.truth in w,'errors initial stock profile',
              [(int(x)^z.truth).bit_count() for x in (z.initial,z.stock,top)],flush=True)


if __name__=='__main__':
    for t in cases:
        check(*t)
    extra()
