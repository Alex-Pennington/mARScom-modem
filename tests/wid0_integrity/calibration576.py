# SPDX-License-Identifier: GPL-3.0-or-later
"""576: early-prefix cross-validation gate for causal phase model.
Fresh 10 synthetic 566 sequences. No native WID 0, EOM, delivery or
changed protection. Phase learned on first 20 anchors; later disjoint
horizon pairs check whether phase is predictive, with held fit-noise
covariance and no access to held waveform. Abstain if validation fails.
"""
import json
from time import process_time
import numpy as np
import calibration566 as b
import calibration573 as p
CASES=tuple((x[0],x[1]+100000,*x[2:]) for x in b.CASES)
# Training phase ends at 19; independent validation anchors and targets.
# Each prior point appears once across all horizons, both paths tested.
PAIRS=((20,21),(22,24),(25,29),(30,31),(32,34),(35,38))

def validate(B,V,w,pv):
    # Explicit comparison of known earlier-fit observations, not actual
    # gain truth. Whiten on common coefficient difference covariance.
    # Need no elevated total whitened error at each horizon pair and
    # no per-path regression aggregated at the paired horizon level.
    rows=[]
    for i,j in PAIRS:
        h=j-i;mu,C=p.forecast(B[i],V[i],w,pv,h)
        diff=[B[j]-B[i],B[j]-mu]
        base=V[i]+V[j]
        # Use common whitened direction for mean error. Independently
        # verify predictive uncertainty via covariance-aware log score.
        err=[float(e@np.linalg.solve(base,e)) for e in diff]
        cov=[base,C+V[j]]
        nll=[.5*(np.linalg.slogdet(z)[1]+float(e@np.linalg.solve(z,e))) for z,e in zip(cov,diff)]
        paths=[]
        for k in range(2):
            ix=[k,k+2];D=base[np.ix_(ix,ix)]
            paths.append([float(e[ix]@np.linalg.solve(D,e[ix])) for e in diff])
        rows.append(dict(h=h,mean=err,nll=nll,paths=paths))
    total=np.array([r['mean'] for r in rows])
    path=np.array([r['paths'] for r in rows]).sum(axis=0)
    nll=np.array([r['nll'] for r in rows]).sum(axis=0)
    # Frozen conservative transfer gate, not a threshold fitted from
    # 573 held outcomes: all validation mean errors nonincreasing,
    # both path aggregate errors nonincreasing, aggregate NLL nonincreasing.
    passed=bool(np.any(pv>0) and np.all(total[:,1]<=total[:,0]+1e-12)
        and np.all(path[:,1]<=path[:,0]+1e-12) and nll[1]<=nll[0]+1e-12
        and np.any(total[:,1]<total[:,0]-1e-12))
    return passed,rows

def run(case,M,R):
    label,seed,_,_,_,_,delay=case
    B,V,held,R=b.observations(case,M,R)
    w,pv,stats=p.phase_fit(B,V)
    enabled,validation=validate(B,V,w,pv)
    q,n=p.innovation(B,V,np.zeros(2));qr,nr=p.innovation(B,V,w)
    rows=[[],[],[]];los=[0,0,0]
    for h in b.HORIZONS:
        mu,C=p.forecast(B[-1],V[-1],w,pv,h)
        means=[B[-1],mu,mu if enabled else B[-1]]
        covs=[V[-1]+h*q*np.eye(4),C+h*qr*np.eye(4),
                C+h*qr*np.eye(4) if enabled else V[-1]+h*q*np.eye(4)]
        X,y,digits=held[h-1];alt=[]
        for k in (1,2,3,4):
            d=digits.copy();d[k]^=1;alt.append(b.design(d,delay))
        for v in b.projections(X,alt,B[-1]):
            E=X.T@v;noise=v@R@v;rr=[]
            for i,(mu,C) in enumerate(zip(means,covs)):
                e=float(v@(y-X@mu));s=float(noise+E@C@E)
                assert s>0 and np.isfinite(e) and np.isfinite(s)
                rows[i].append((e,s));rr.append(e)
            for i in (1,2):los[i]+=int(abs(rr[i])>abs(rr[0])+1e-12)
    score=[b.score(x) for x in rows]
    passes=[bool(s[0]<=score[0][0]+1e-12 and .5<=s[1]<=2 and s[2]<=score[0][2]+1e-12 and los[i]==0)
            for i,s in enumerate(score)]
    if not enabled:assert np.array_equal(rows[0],rows[2])
    return dict(label=label,seed=seed,enabled=enabled,phase=w.tolist(),phase_variance=pv.tolist(),
                validation=validation,score=score,direction_losses=los,pass_gate=passes)

def main():
    t=process_time();M,R=b.covariance()
    assert len(set(x for pair in PAIRS for x in pair))==2*len(PAIRS)
    assert min(x for pair in PAIRS for x in pair)>=p.SPLIT
    assert max(x for pair in PAIRS for x in pair)<b.TRAIN-1
    for c in CASES:print(json.dumps(run(c,M,R)),flush=True)
    print(json.dumps({'cpu_s':process_time()-t}))

if __name__=='__main__':main()
