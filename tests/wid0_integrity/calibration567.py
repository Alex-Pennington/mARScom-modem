# SPDX-License-Identifier: GPL-3.0-or-later
"""567: test lower-dimensional path diffusion calibration on new fixture seeds.

Same 566 guarded operator, exact propagated fit noise, same nearest mean,
no slope. Fit a two-path isotropic-quadrature process diffusion per horizon
from training-prefix groups only; compare pooling across horizon and
count-based shrinkage to pooled path diffusion. No 566 held scores enter
the procedure. This is a model diagnostic, not a native WID 0 test.
"""
import json
from time import process_time
import numpy as np
import calibration566 as base

# Same geometry strata, entirely disjoint seeds; no score-dependent selection.
CASES=tuple((c[0],c[1]+10000,*c[2:]) for c in base.CASES)

def diagonal_path(Q):
    # Gain vector is Re(path0,path1), Im(path0,path1). Pool each path's
    # two quadratures; independent process prior, not independent observation
    # noise. The exact full GLS coefficient covariance is still propagated.
    return (np.diag(Q)[:2]+np.diag(Q)[2:])/2

def moments(B,V,h):
    # Same disjoint grouping as 566. Estimate uncentered path innovation
    # powers directly (not after clipping a noisy 4x4 eigensystem).
    terms=[]
    for j in range(1,base.TRAIN-1-h,h+2):
        e=B[j+h]-B[j]
        terms.append(diagonal_path(np.outer(e,e)-V[j]-V[j+h]))
    return np.mean(terms,axis=0),len(terms)

def process(path):
    return np.diag(np.tile(np.maximum(path,0),2))

def run(case,M,R):
    label,seed,_,_,_,_,delay=case
    B,V,held,R=base.observations(case,M,R)
    q,n0=base.model_error(B,V,1,False)
    scalar=np.trace(q)/4
    ms=[(h,*moments(B,V,h)) for h in base.HORIZONS]
    # Fit per-step random-walk power pooled across gap lengths. Pool before
    # clipping; the raw moment estimates have bias due to finite path data.
    weight=sum(n for h,p,n in ms)
    pooled=np.maximum(sum(n*p/h for h,p,n in ms)/weight,0)
    rows=[[],[],[]];by_h=[]
    for h,p,n in ms:
        # Count-based prior of two pseudo-observations (two path powers):
        # regularize horizon-specific diffusion toward pooled lower-dim
        # reference; no parameter set from held results.
        shrunk=np.maximum((n*p+2*h*pooled)/(n+2),0)
        Cs=[V[-1]+h*scalar*np.eye(4),V[-1]+process(h*pooled),V[-1]+process(shrunk)]
        X,y,digits=held[h-1]
        alt=[]
        for k in (1,2,3,4):
            d=digits.copy();d[k]^=1;alt.append(base.design(d,delay))
        here=[[],[],[]]
        for v in base.projections(X,alt,B[-1]):
            E=X.T@v;noise=v@R@v;e=float(v@(y-X@B[-1]))
            for a,C in enumerate(Cs):
                s=float(noise+E@C@E);assert s>0 and np.isfinite(s)
                here[a].append((e,s));rows[a].append((e,s))
        by_h.append(dict(h=h,count=n,score=[base.score(x) for x in here],
            moment=p.tolist(),shrunk=shrunk.tolist()))
    s=[base.score(x) for x in rows]
    # Identical nearest mean/directions by construction; score calibration and
    # NLL without any post-hoc selection between candidates.
    assert all(abs(x[0]-s[0][0])<1e-12 for x in s)
    passed=[bool(.5<=x[1]<=2 and x[2]<=s[0][2]+1e-12) for x in s]
    return dict(label=label,seed=seed,score=s,pass_gate=passed,
        one_step_scalar=float(scalar),pooled=pooled.tolist(),horizon=by_h)

def main():
    M,R=base.covariance()
    t=process_time()
    for c in CASES:print(json.dumps(run(c,M,R)),flush=True)
    print(json.dumps({'cpu_s':process_time()-t}))

if __name__=='__main__':main()
