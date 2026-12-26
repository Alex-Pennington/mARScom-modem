# SPDX-License-Identifier: GPL-3.0-or-later
"""566: public synthetic path/horizon transfer fixture, NOT native WID 0.

Known Walsh-chip segments on a fixed half-rate grid, two path columns, a
finite real-to-complex FIR noise operator and exact guarded observation
covariance. No decoder, candidate, EOM, truth labels or native lock. The
gain truth and noise draws only synthesize observations; forecasts consume
earlier observed GLS coefficients and exact geometry/noise covariance.
"""
import json
from time import process_time
import numpy as np
from scipy.linalg import hadamard, cho_factor, cho_solve

# Frozen geometry and seeds before evaluation.
NS=192; GUARD=64; STRIDE=NS+2*GUARD
TRAIN=40; HORIZONS=(1,2,4); LOAD=.0005
W=hadamard(32).astype(float)
# Amplitudes, per-path phase drift in rad/segment, AR amplitude, noise,
# delay in half-rate samples; easy/static, asymmetric drift, fast evolving,
# weak path, null. Two disjoint sequences per condition.
CASES=(
    ('easy',5660001,(1.,.6),(.0,.0),(.0,.0),.05,10),
    ('easy',5660002,(1.,.6),(.0,.0),(.0,.0),.05,10),
    ('slow',5660101,(1.,.75),(.025,-.065),(.03,.06),.12,10),
    ('slow',5660102,(1.,.75),(.025,-.065),(.03,.06),.12,10),
    ('fast',5660201,(.9,.9),(.13,-.20),(.12,.16),.22,20),
    ('fast',5660202,(.9,.9),(.13,-.20),(.12,.16),.22,20),
    ('weak',5660301,(1.,.08),(.02,-.28),(.03,.04),.15,5),
    ('weak',5660302,(1.,.08),(.02,-.28),(.03,.04),.15,5),
    ('null',5660401,(0.,0.),(.0,.0),(.0,.0),.22,10),
    ('null',5660402,(0.,0.),(.0,.0),(.0,.0),.22,10),
)

def pulse():
    # Same rolloff family as native operator, half-rate 2 samples/chip.
    t=np.arange(-16,17)/2
    b=.35
    h=np.full_like(t,1-b+4*b/np.pi)
    x=t[t!=0]
    h[t!=0]=(np.sin(np.pi*(1-b)*x)+4*b*x*np.cos(np.pi*(1+b)*x))/(np.pi*x*(1-(4*b*x)**2))
    return h/np.linalg.norm(h)

def realmat(x):
    return np.block([[x.real,-x.imag],[x.imag,x.real]])

def vec(z):
    return np.r_[z.real,z.imag]

def design(digits,delay):
    x=np.zeros(STRIDE,complex)
    # 5 Walsh digits (320 half-rate samples); known guard chips too.
    x[::2]=W[digits].ravel()
    a=np.convolve(x,pulse(),'same')
    columns=np.column_stack([a,np.r_[np.zeros(delay),a[:-delay]]])
    # Fixed known carrier frame rotation shared by both paths.
    rot=np.exp(1j*.11*np.arange(STRIDE))
    return realmat((columns*rot[:,None])[GUARD:GUARD+NS])

def covariance():
    # Actual real white input passed through a complex finite FIR, plus the
    # explicitly injected independent real-output diagonal load.
    k=np.arange(-10,11)
    kernel=np.sinc(k/3.7)*np.hamming(len(k))*np.exp(1j*.87*k)
    kernel/=np.linalg.norm(kernel)
    G=np.zeros((NS,NS+len(k)-1),complex)
    idx=np.arange(NS)[:,None]+np.arange(len(k))[None,:]
    G[np.arange(NS)[:,None],idx]=kernel
    G*=np.exp(1j*.11*np.arange(GUARD,GUARD+NS))[:,None]
    M=np.vstack([G.real,G.imag])
    R=M@M.T+LOAD*np.eye(2*NS)
    # Independent direct inner-product check of FIR covariance entries.
    for i,j in ((0,1),(4,13),(NS+5,7),(NS+31,NS+37),(0,NS-1)):
        np.testing.assert_allclose(R[i,j],M[i]@M[j]+LOAD*(i==j),atol=1e-14)
    assert len(k)-1<2*GUARD and len(pulse())-1+max(c[-1] for c in CASES)<GUARD
    return M,R

def gls(X,y,Rfactor):
    T=cho_solve(Rfactor,X).T
    H=T@X
    V=np.linalg.inv(H)
    K=V@T
    np.testing.assert_allclose(K@X,np.eye(4),atol=1e-10)
    return K@y,V,K

def positive(C):
    C=(C+C.T)*.5
    d,v=np.linalg.eigh(C)
    return (v*np.maximum(d,0))@v.T

def model_error(B,V,h,linear):
    # Nonoverlapping prefix groups for each horizon; different horizons and
    # directions still dependent. No re-use of held anchor or future data in
    # training: last calibration target strictly precedes the held anchor.
    terms=[]
    for j in range(1,TRAIN-1-h,h+2):
        pred=(1+h)*B[j]-h*B[j-1] if linear else B[j]
        var=(1+h)**2*V[j]+h*h*V[j-1] if linear else V[j]
        e=B[j+h]-pred
        terms.append(np.outer(e,e)-var-V[j+h])
    # Uncentered second moment retains forecast bias as uncertainty; clip
    # negative eigenvalues due to finite sample calibration, no held fit.
    return positive(np.mean(terms,axis=0)),len(terms)

def projections(X,alt,beta):
    # Fixed local Walsh row changes and quadrature on four time spans; these
    # are bit-like contrasts, not actual WID 0 bits or a decoder outcome.
    for A in alt:
        v=(X-A)@beta
        # Directions only use known held waveform + prior forecast; tiny
        # null amplitude still has finite normalization.
        assert np.linalg.norm(v)>1e-12
        yield v/np.linalg.norm(v)
    x=X@beta
    q=np.r_[-x[NS:],x[:NS]]
    for j in range(4):
        mask=np.tile((np.arange(NS)//(NS//4))==j,2)
        v=q*mask
        yield v/np.linalg.norm(v)

def score(rows):
    a=np.asarray(rows)
    e=a[:,0];v=a[:,1]
    return [float(np.sqrt(np.mean(e*e))),float(np.mean(e*e/v)),
            float(.5*np.mean(np.log(v)+e*e/v)),float(np.mean(np.sqrt(v)))]

def observations(case,M,R):
    label,seed,amp,phase,drift,sigma,delay=case
    rng=np.random.default_rng(seed)
    R=R*sigma*sigma
    Rf=cho_factor(R)
    B=[];V=[];held=[]
    z=(rng.normal(size=2)+1j*rng.normal(size=2))*.15
    for j in range(TRAIN+max(HORIZONS)):
        # Only generator sees true gains. No output or predictor input.
        z=.75*z+np.asarray(drift)*(rng.normal(size=2)+1j*rng.normal(size=2))
        gains=(np.asarray(amp)+z*np.asarray([d!=0 for d in drift]))*np.exp(1j*np.asarray(phase)*j)
        if label=='null':gains[:]=0
        # Random known Walsh symbols. Distinct per segment & seed.
        digits=rng.integers(0,32,5)
        X=design(digits,delay)
        y=X@vec(gains)+sigma*(M@rng.normal(size=M.shape[1])+np.sqrt(LOAD)*rng.normal(size=2*NS))
        if j<TRAIN:
            beta,v,K=gls(X,y,Rf)
            np.testing.assert_allclose(K@R@K.T,v,atol=1e-10,rtol=1e-9)
            B.append(beta);V.append(v)
        else:
            held.append((X,y,digits))
    return B,V,held,R

def run(case,M,R):
    label,seed,amp,phase,drift,sigma,delay=case
    B,V,held,R=observations(case,M,R)
    # Fixed earlier-prefix calibration, no held y read until below.
    iso,n0=model_error(B,V,1,False);scalar=float(np.trace(iso)/4)
    Q=[(h,*model_error(B,V,h,False),*model_error(B,V,h,True)) for h in HORIZONS]
    rows=[[],[],[]];by_h=[];direction_losses=[0,0,0]
    prior=B[-1]
    for h,q,n,qs,ns in Q:
        X,y,digits=held[h-1]
        alt=[]
        for k in (1,2,3,4):
            d=digits.copy();d[k]^=1;alt.append(design(d,delay))
        means=[prior,prior,(1+h)*prior-h*B[-2]]
        covs=[V[-1]+h*scalar*np.eye(4),V[-1]+q,(1+h)**2*V[-1]+h*h*V[-2]+qs]
        here=[[],[],[]]
        for v in projections(X,alt,prior):
            E=X.T@v
            # Direct held observation covariance plus actual fit-noise
            # propagation through causal gain forecast and path process.
            noise=v@R@v
            for a,(mu,C) in enumerate(zip(means,covs)):
                r=float(v@(y-X@mu));s=float(noise+E@C@E)
                assert np.isfinite(r) and np.isfinite(s) and s>0
                here[a].append((r,s));rows[a].append((r,s))
        for a in (1,2):
            direction_losses[a]+=sum(abs(x[0])>abs(y[0])+1e-12 for x,y in zip(here[a],here[0]))
        by_h.append(dict(h=h,n=n,n_slope=ns,score=[score(x) for x in here],
            process_trace=float(np.trace(q)),slope_trace=float(np.trace(qs))))
    s=[score(x) for x in rows]
    # Per-sequence strict nondegradation and 0.5..2 mean z² calibration.
    # Same direction count and tolerances across arms (within 1e-12).
    passed=[x[0]<=s[0][0]+1e-12 and .5<=x[1]<=2 and x[2]<=s[0][2]+1e-12 and
            direction_losses[a]==0 for a,x in enumerate(s)]
    return dict(label=label,seed=seed,score=s,direction_losses=direction_losses,
        pass_gate=passed,one_step_scalar=scalar,calibration_count=n0,horizon=by_h)

def main():
    M,R=covariance()
    t=process_time()
    for c in CASES:print(json.dumps(run(c,M,R)),flush=True)
    print(json.dumps({'cpu_s':process_time()-t}))

if __name__=='__main__':main()
