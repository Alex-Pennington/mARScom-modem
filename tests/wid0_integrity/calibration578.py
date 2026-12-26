# SPDX-License-Identifier: GPL-3.0-or-later
"""578: local radial/tangent innovation second moments, nearest mean fixed.
566 guarded synthetic operator only, not native WID 0. No held tuning.
A wrapped phase change appears as tangent and radial chord displacement.
Estimate the chord powers directly, not an unwrapped linear phase forecast.
"""
import json
from time import process_time
import numpy as np
import calibration566 as b

CASES=tuple((c[0],c[1]+120000,*c[2:]) for c in b.CASES)
SNR=9.
MIN=4
PSEUDO=2.
TAIL=3.841458820694124 # descriptive two-sided marginal normal 95% threshold

def basis(x,C):
    power=float(x@x)
    if not np.isfinite(power) or power<SNR*np.trace(C) or power<=0:return None
    u=x/np.sqrt(power)
    return np.column_stack([u,[-u[1],u[0]]])

def moments(B,V,h,scalar):
    # Training groups exactly as 566, no calibration target at final anchor.
    # Noise debiasing conditional on the estimated anchor basis is approximate
    # because the basis is itself noisy. Gate weak anchors; do not claim exact
    # uncertainty of that orientation beyond the exact propagated GLS noise.
    v=np.zeros((2,2));counts=np.zeros(2,dtype=int)
    for j in range(1,b.TRAIN-1-h,h+2):
        e=B[j+h]-B[j]
        W=np.outer(e,e)-V[j]-V[j+h]
        for k in range(2):
            ix=[k,k+2];T=basis(B[j][ix],V[j][np.ix_(ix,ix)])
            if T is None:continue
            v[k]+=np.diag(T.T@W[np.ix_(ix,ix)]@T)
            counts[k]+=1
    Q=h*scalar*np.eye(4);active=[]
    for k,n in enumerate(counts):
        ix=[k,k+2];T=basis(B[-1][ix],V[-1][np.ix_(ix,ix)])
        active.append(bool(n>=MIN and T is not None))
        if active[-1]:
            p=np.maximum((v[k]+PSEUDO*h*scalar)/(n+PSEUDO),0)
            Q[np.ix_(ix,ix)]=(T*p)@T.T
    return Q,counts.tolist(),active

def verify():
    x=np.array([3.,4.]);C=np.eye(2)*.01
    A=basis(x,C)
    np.testing.assert_allclose(A.T@A,np.eye(2),atol=1e-14)
    np.testing.assert_allclose(A.T@x,[5,0],atol=1e-14)
    assert basis(np.zeros(2),C) is None
    # Rotating the whole reference frame rotates predicted uncertainty.
    for ang in (.23,-1.4):
        T=np.array([[np.cos(ang),-np.sin(ang)],[np.sin(ang),np.cos(ang)]])
        np.testing.assert_allclose(basis(T@x,T@C@T.T),T@A,atol=1e-14)
    B=[np.array([1.,0.,0.,0.])]*b.TRAIN
    V=[np.eye(4)*.001]*b.TRAIN
    Q,n,active=moments(B,V,1,.025)
    assert active==[True,False] and n[1]==0
    assert np.linalg.eigvalsh(Q).min()>=-1e-14
    np.testing.assert_allclose(Q[np.ix_([1,3],[1,3])],.025*np.eye(2))
    Q,n,a=moments([np.zeros(4)]*b.TRAIN,V,4,.025)
    np.testing.assert_allclose(Q,.1*np.eye(4));assert not any(a)

def tail(rows):
    a=np.array(rows);z=a[:,0]**2/a[:,1]
    return [int((z>TAIL).sum()),float(z.max())]

def run(case,M,R):
    label,seed,*_,delay=case
    B,V,held,R=b.observations(case,M,R)
    Q,n=b.model_error(B,V,1,False);scalar=float(np.trace(Q)/4)
    rows=[[],[]];by=[]
    for h in b.HORIZONS:
        q,counts,active=moments(B,V,h,scalar)
        assert np.linalg.eigvalsh(q).min()>=-1e-12
        C=[V[-1]+h*scalar*np.eye(4),V[-1]+q]
        X,y,digits=held[h-1];alt=[]
        for k in (1,2,3,4):
            d=digits.copy();d[k]^=1;alt.append(b.design(d,delay))
        here=[[],[]]
        for v in b.projections(X,alt,B[-1]):
            E=X.T@v;r=float(v@(y-X@B[-1]));noise=v@R@v
            for k,c in enumerate(C):
                s=float(noise+E@c@E);assert s>0 and np.isfinite(s)
                here[k].append((r,s));rows[k].append((r,s))
        by.append(dict(h=h,counts=counts,active=active,process_trace=float(np.trace(q)),
                       score=[b.score(x) for x in here],tail=[tail(x) for x in here]))
    s=[b.score(x) for x in rows];t=[tail(x) for x in rows]
    assert s[0][0]==s[1][0] and np.array_equal(np.array(rows[0])[:,0],np.array(rows[1])[:,0])
    passed=[bool(.5<=a[1]<=2 and a[2]<=s[0][2]+1e-12) for a in s]
    # Extra tail safety screen. Observations are correlated within one seed;
    # no 240-independent-trials inference or claimed exact 95% coverage.
    tail_pass=[bool(x[0]<=t[0][0] and x[1]<=t[0][1]+1e-12) for x in t]
    return dict(label=label,seed=seed,scalar=scalar,n=n,score=s,tail=t,
                pass_gate=passed,tail_nonregression=tail_pass,horizon=by)

def main():
    verify();M,R=b.covariance();start=process_time()
    for c in CASES:print(json.dumps(run(c,M,R)),flush=True)
    print(json.dumps(dict(cpu_s=process_time()-start)))

if __name__=='__main__':main()
