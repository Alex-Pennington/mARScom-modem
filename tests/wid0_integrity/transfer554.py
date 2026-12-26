# SPDX-License-Identifier: GPL-3.0-or-later
"""Actual noisy guarded fits with the calibrated real-linear operator.

Oracle geometry only: exact synthetic clock, path delays and resolved
lock. The previous word uses observable agreement, not payload truth.
No target labels participate in training. Never a receiver rule.
"""
from dataclasses import replace
from time import process_time
import numpy as np
from scipy.linalg import cholesky
from tangent552 import fixture, weight, models, replay, whiten
from operator554 import Physical
from midpoint551 import margin, predict_pair
from transfer552 import prediction
from attribution550 import covariance
from predictive550 import masks, prior_normal
from kernel547 import design, times, sections, white, stock, root, passes


def realmatrix(a):
    return np.block([[a.real,-a.imag],[a.imag,a.real]])


def vector(x):
    return np.concatenate([x.real,x.imag],axis=0)


def complexvec(x):
    k=len(x)//2
    return x[:k]+1j*x[k:]


def previous(p,rot,f,n,noise_factory=None):
    # Receiver agreement only. Oracle sample coordinates for this prior
    # are reconstructed from the saved simulator/native replay.
    b=p.block-1
    z=stock.grid(p.seed,b,root,'stock')
    w=passes(p.seed,b,root,'stock')
    assert len(set(w))==1
    q=replace(p,block=b,z=z,before=w[0],after=w[0])
    _,_,_,_,cf,t=replay(q)
    r=np.exp(-2j*np.pi*(f-cf)*(times(z)-2)*1280/4800)
    op=Physical(q,z,n,t[1],cf,r,relative=-2)
    A=op.columns(w[0],image=True)
    y=z.y[1]*r
    if noise_factory is None:
        def whiten_history(a):
            return vector(sections(z,a,f))
    else:
        noise=noise_factory(t[1],cf,r)
        def whiten_history(a):
            from scipy.linalg import solve_triangular
            digit=(z.start+np.arange(len(y)))//64
            rows=[]
            for j in np.unique(digit):
                take=np.flatnonzero(digit==j)
                W=cholesky(noise.cov(take),lower=True)
                rows.append(solve_triangular(W,vector(a[take]),lower=True)/np.sqrt(2))
            return np.vstack(rows)
    data=whiten_history(np.column_stack([A,y]))
    H=data[:,:-1].T@data[:,:-1]
    rhs=data[:,:-1].T@data[:,-1]
    # Match the earlier scale convention: quadratic per-path fit, six
    # complex parameters (twelve real), and mean squared path gain.
    op.basis=np.polynomial.legendre.legvander(op.time+2,2)
    op.endbasis=np.polynomial.legendre.legvander(op.gridtime+2,2)
    Q=op.columns(w[0],image=True)
    a=whiten_history(np.column_stack([Q,y]))
    beta,_,rank,_=np.linalg.lstsq(a[:,:-1],a[:,-1],rcond=1e-10)
    assert rank==12
    err=a[:,-1]-a[:,:-1]@beta
    scale=np.vdot(err,err).real/(len(y)-6)
    g=op.endbasis@complexvec(beta).reshape(2,3).T
    power=np.mean(abs(g)**2)
    assert scale>0 and power>0
    return H+scale/power*np.eye(len(H)),rhs,scale


def train(z,A,f,H,rhs,side,drop,noise=None,real_training=False):
    digit,test,training,allowed=masks(z,side)
    held=np.flatnonzero(test & (digit!=drop))
    fit=np.flatnonzero(training & allowed[drop])
    K=np.zeros((2*len(held),2*len(fit)))
    X=vector(A[held])
    g=np.linalg.solve(H,rhs)
    n=len(held);m=len(fit)
    for j in np.unique(digit[held]):
        out=np.flatnonzero(digit[held]==j)
        valid=allowed[j,fit]
        T=np.zeros((A.shape[-1],2*m))
        for i in np.unique(digit[fit[valid]]):
            use=np.flatnonzero(valid & (digit[fit]==i))
            if real_training:
                R=noise.cov(fit[use])
                rhs2=.5*np.linalg.solve(R,vector(A[fit[use]])).T
                T[:,np.r_[use,use+m]]=rhs2
            else:
                w=white(len(use),f)
                part=(w@A[fit[use]]).conj().T@w
                T[:,use]=part.real
                T[:,use+m]=-part.imag
        normal=H+T@vector(A[fit])
        rows=np.r_[out,out+n]
        K[rows]=X[rows]@np.linalg.solve(normal,T)
    K*=.5
    B=X-K@vector(A[fit])
    offset=B@g
    R=realmatrix(covariance(f,np.r_[held,fit]))/2 if noise is None else noise.cov(np.r_[held,fit])
    order=np.r_[np.arange(n),np.arange(n)+n+m,np.arange(n,n+m),np.arange(n,n+m)+n+m]
    R=R[np.ix_(order,order)]
    D=np.column_stack([np.eye(2*n),-K])
    S=D@R@D.T+.5*B@np.linalg.solve(H,B.T)
    np.testing.assert_allclose(S,S.T,atol=1e-8)
    return held,fit,K,offset,S


def results(z,A,y,clean,f,H,rhs,scale,side,drop,L,idx,noise=None,real_training=False):
    arms=[train(z,a,f,H,rhs,side,drop,noise,real_training) for a in A]
    for held,*_ in arms:
        np.testing.assert_equal(held,idx)
    def fit(values,scoring):
        pred=np.stack([complexvec(offset+K@vector(values[fit])) for _,fit,K,offset,_ in arms])
        return margin(whiten(L,scoring[idx]),whiten(L,pred)),pred
    # Actual gain training/scoring, clean training / noisy scoring,
    # noisy training / clean scoring, and both clean. History stays noisy.
    frozen=[];matched=[]
    M=cholesky(scale*(arms[0][-1]+arms[1][-1])/2,lower=True)
    for tr,sc in [(y,y),(clean[0],y),(y,clean[0]),(clean[0],clean[0])]:
        v,pred=fit(tr,sc)
        frozen.append(v)
        errors=whiten(M,vector(sc[idx]-pred[0])),whiten(M,vector(sc[idx]-pred[1]))
        matched.append(.5*(np.linalg.norm(errors[1])**2-np.linalg.norm(errors[0])**2))
    return np.array(frozen),np.array(matched)


def run(limit=None):
    p,group,pool,z,y,f,rot,prior,scale,_,_=fixture()
    fresh_prior=None
    for rival,drop in [(int(pool[280]),10),(int(pool[280]),40),(group[2],12),(group[2],17)][:limit]:
        start=process_time()
        words=[group[0],rival]
        x,_,_,g,cf,t=replay(replace(p,before=words[0],after=words[1]))
        exact=g[1:,0]*rot
        waves=models(z,words)[1]
        idx,L=weight(z,waves,f,prior,scale,1,drop)
        op=Physical(p,z,x.shape[1],t[0],cf,rot)
        if fresh_prior is None:
            fresh_prior=previous(p,rot,f,x.shape[1])
            print('scale old/new',scale,fresh_prior[-1],flush=True)
        # Check general real-coordinate prediction and covariance against
        # the original complex-linear 552 half-blend before transfer.
        C=prior_normal(prior)
        X=[design(w,times(z)) for w in waves]
        old=[np.column_stack([a,1j*a]) for a in X]
        old_values,old_match=results(z,old,y,exact,f,realmatrix(C[:-1,:-1]),
                                     vector(C[:-1,-1]),scale,1,drop,L,idx)
        expected=margin(whiten(L,y[idx]),whiten(L,prediction(z,y,f,prior,1,drop,waves)[:,idx]))
        np.testing.assert_allclose(old_values[0],expected,atol=1e-7)
        np.testing.assert_allclose(old_match,old_values,atol=1e-7)
        print('bits', (words[0]^words[1]).bit_count(),'drop',drop,
              'old fit x score',old_values.round(6),flush=True)
        A=[op.columns(w,image=True) for w in words]
        frozen,matched=results(z,A,y,exact,f,*fresh_prior,1,drop,L,idx)
        print('new frozen',frozen.round(6),'new matched real',matched.round(6),
              'CPU',round(process_time()-start,3),flush=True)


if __name__=='__main__':
    run()
