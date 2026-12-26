# SPDX-License-Identifier: GPL-3.0-or-later
"""573: causal per-path phase rotation on fresh 566 surrogate sequences.
No native WID 0, EOM, target payload, held tuning or delivery. Phase fit
first 20 training anchors (disjoint adjacent pairs); second half of
prefix estimates shared baseline diffusion or rotation innovations.
Retain full propagated GLS covariance and add phase-fit uncertainty.
"""
import json
from time import process_time
import numpy as np
import calibration566 as base

CASES=tuple((c[0],c[1]+70000,*c[2:]) for c in base.CASES)
SPLIT=20
SNR=9.
MIN_PAIRS=6
COHERENCE=.8

def phase_fit(B,V):
    omega=np.zeros(2);variance=np.zeros(2);stats=[]
    for path in range(2):
        ix=[path,path+2];angle=[];weight=[]
        for j in range(0,SPLIT-1,2):
            pair=[];noise=[]
            for k in (j,j+1):
                q=B[k][ix];C=V[k][np.ix_(ix,ix)]
                a=float(q@q)
                if a<SNR*np.trace(C):break
                grad=np.array([-q[1],q[0]])/a
                pair.append(complex(*q));noise.append(float(grad@C@grad))
            if len(pair)==2:
                angle.append(np.angle(pair[1]*pair[0].conjugate()))
                weight.append(1/max(sum(noise),1e-12))
        angle=np.array(angle);weight=np.array(weight);n=len(angle)
        if n:
            W=weight.sum();eff=W*W/(weight@weight)
            z=np.sum(weight*np.exp(1j*angle))/W
            coherent=abs(z)
            if n>=MIN_PAIRS and eff>=MIN_PAIRS and coherent>=COHERENCE:
                omega[path]=np.angle(z)
                diff=np.angle(np.exp(1j*(angle-omega[path])))
                # Conservative phase SE: measurement precision or empirical
                # increment scatter, whichever larger. Fit on disjoint pairs.
                variance[path]=max(1/W,float(weight@(diff*diff)/W)/eff)
        else:eff=coherent=0.
        stats.append(dict(pairs=n,effective=float(eff),coherence=float(coherent),
                          active=bool(variance[path]>0)))
    return omega,variance,stats

def transform(omega,h):
    phase=omega*h;C=np.diag(np.cos(phase));S=np.diag(np.sin(phase))
    return np.block([[C,-S],[S,C]])

def forecast(B,V,omega,pvar,h):
    T=transform(omega,h);mu=T@B;J=np.zeros((4,2))
    for k in range(2):J[k,k]=-h*mu[k+2];J[k+2,k]=h*mu[k]
    return mu,T@V@T.T+(J*pvar)@J.T

def innovation(B,V,omega):
    # Disjoint from phase fit and held anchor. Same later prefix pairs
    # for all arms, no covariance learned from held scores.
    out=[]
    T=transform(omega,1)
    for j in range(SPLIT,base.TRAIN-2,2):
        e=B[j+1]-T@B[j]
        out.append(np.outer(e,e)-V[j+1]-T@V[j]@T.T)
    Q=base.positive(np.mean(out,axis=0))
    return float(np.trace(Q)/4),len(out)

def verify():
    B=np.array([1.,.2,.5,-.4]);V=np.diag([.1,.3,.2,.4])
    w=np.array([.2,-.3]);v=np.array([.01,.02]);h=3
    mu,C=forecast(B,V,w,v,h)
    np.testing.assert_allclose(transform(w,h)@transform(-w,h),np.eye(4),atol=1e-12)
    eps=1e-6
    J=np.column_stack([(transform(w+eps*np.eye(2)[k],h)@B-transform(w-eps*np.eye(2)[k],h)@B)/(2*eps) for k in range(2)])
    T=transform(w,h)
    np.testing.assert_allclose(mu,T@B,atol=1e-12)
    np.testing.assert_allclose(C,T@V@T.T+(J*v)@J.T,atol=1e-10)
    mm,cv=forecast(B,V,np.zeros(2),np.zeros(2),h)
    np.testing.assert_allclose(mm,B,atol=0);np.testing.assert_allclose(cv,V,atol=0)
    # Exact deterministic rotations, weak and null path abstention.
    X=[transform(w,j)@B for j in range(base.TRAIN)]
    a,z,st=phase_fit(X,[1e-4*np.eye(4)]*len(X))
    np.testing.assert_allclose(a,w,atol=1e-12)
    a,z,st=phase_fit([np.zeros(4)]*len(X),[V]*len(X));assert not np.any(z)

def run(case,M,R):
    label,seed,_,_,_,_,delay=case
    B,V,held,R=base.observations(case,M,R)
    w,pv,stats=phase_fit(B,V)
    q,n=innovation(B,V,np.zeros(2));qr,nr=innovation(B,V,w)
    rows=[[],[],[]];los=[0,0,0];by=[]
    for h in base.HORIZONS:
        mu,C=forecast(B[-1],V[-1],w,pv,h)
        means=[B[-1],mu,mu]
        Cs=[V[-1]+h*q*np.eye(4),C+h*q*np.eye(4),C+h*qr*np.eye(4)]
        X,y,digits=held[h-1];alts=[]
        for k in (1,2,3,4):
            d=digits.copy();d[k]^=1;alts.append(base.design(d,delay))
        here=[[],[],[]]
        # Identical held direction based on nearest prior, not candidate.
        for v in base.projections(X,alts,B[-1]):
            E=X.T@v;noise=v@R@v
            for i,(a,b) in enumerate(zip(means,Cs)):
                r=float(v@(y-X@a));s=float(noise+E@b@E)
                assert s>0 and np.isfinite(r) and np.isfinite(s)
                here[i].append((r,s));rows[i].append((r,s))
        for i in (1,2):
            los[i]+=sum(abs(a[0])>abs(b[0])+1e-12 for a,b in zip(here[i],here[0]))
        by.append([h,[base.score(x) for x in here]])
    scores=[base.score(x) for x in rows]
    passed=[bool(a[0]<=scores[0][0]+1e-12 and .5<=a[1]<=2 and a[2]<=scores[0][2]+1e-12 and los[i]==0)
            for i,a in enumerate(scores)]
    return dict(label=label,seed=seed,phase=w.tolist(),phase_variance=pv.tolist(),stats=stats,
        innovation=[q,qr],count=[n,nr],score=scores,direction_losses=los,pass_gate=passed,horizon=by)

def main():
    verify();M,R=base.covariance();t=process_time()
    for c in CASES:print(json.dumps(run(c,M,R)),flush=True)
    print(json.dumps({'cpu_s':process_time()-t}))

if __name__=='__main__':main()
