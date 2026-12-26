# SPDX-License-Identifier: GPL-3.0-or-later
"""583: two separated earlier-known samples vs one, prospective geometry.
Public native known-chip components only; no native acquisition, disputed EOM
or decoder admission. All fitted geometry chosen on known train spans only.
"""
import argparse,json
from pathlib import Path
from tempfile import TemporaryDirectory
from time import process_time
import numpy as np
from scipy.linalg import cho_factor,cho_solve
import geometry580 as b

# Same native waveform and exact real-noise model as 580. Extra known span,
# no overlap: samples 512..892 & 1536..1916 train, 2304..2684 validation,
# 2816..3196 held; all fractional +.25. Same candidate grid and strength
# floor. Predeclare optional profile gap ln(12)*2 (not a p-value).
STARTS=(512,1536,2304,2816)
CASES=(
 ('nominal',5830001,0,8,.9+.2j,.55-.35j,.035),
 ('dual',5830101,40,19,1+.12j,.6-.35j,.04),
 ('dual',5830102,-40,19,.85-.25j,-.45+.4j,.10),
 ('close',5830201,40,2,1-.10j,.55+.2j,.045),
 ('close_offgrid',5830202,20,3,.85-.2j,.35+.25j,.12),
 ('clock_offgrid',5830203,-20,9,.95+.15j,-.3+.4j,.06),
 ('single',5830301,-40,0,1-.2j,0j,.06),
 ('weak',5830401,40,19,1+.1j,.025-.03j,.085),
 ('null',5830501,0,0,0j,0j,.10),
 ('null',5830502,-40,8,0j,0j,.1),
)
PPM=b.PPM;DELAYS=b.DELAYS;BASE=b.BASE;FLOOR=b.SNR;GAP=2*np.log(len(PPM)*len(DELAYS))

def setup():
    b.GRID=[x+4*np.arange(96)+.25 for x in STARTS]
    token='for(int start:{512,1536,2816})'
    assert b.CPP_MAIN.count(token)==1
    b.CPP_MAIN=b.CPP_MAIN.replace(token,'for(int start:{512,1536,2304,2816})')

def fit(X,Y,R,ntrain):
    p=len(Y[0]);t=ntrain*p
    A=np.vstack(X[:ntrain]);y=np.concatenate(Y[:ntrain]);Q=R[:t,:t]
    g,V,K=b.gls(A,y,Q)
    err=y-A@g;ss=float(err@cho_solve(cho_factor(Q),err))
    n=A.shape[1]//2;power=[]
    for i in range(n):
        ix=[i,i+n];power.append(float(g[ix]@g[ix]/np.trace(V[np.ix_(ix,ix)])))
    return dict(g=g,V=V,K=K,score=ss+2*len(g),power=power,
                cond=float(np.linalg.cond(np.linalg.inv(V))),t=t)

def score(X,Y,R,f,idx,dirs):
    p=len(Y[0]);s=slice(idx*p,(idx+1)*p);A=X[idx];t=f['t']
    mu=A@f['g'];E=Y[idx]-mu
    # Exact cross-window real filtered-noise covariance: common fitted gain
    # and future-window noise can be correlated even without window overlap.
    cross=f['K']@R[:t,s]
    C=R[s,s]+A@f['V']@A.T-A@cross-cross.T@A.T
    assert np.max(np.abs(C-C.T))<1e-8
    a=np.array([(float(v@E),float(v@C@v)) for v in dirs]);e=a[:,0];var=a[:,1]
    assert np.all(var>0)
    return [float(np.sqrt(np.mean(e*e))),float(np.mean(e*e/var)),
            float(.5*np.mean(np.log(var)+e*e/var))],e

def compare(Ds,Y,R,n):
    fits={k:fit(X,Y,R,n) for k,X in Ds.items()}
    # Candidate ordering is training only; do not profile on validation/held.
    elig=sorted([k for k,f in fits.items() if min(f['power'])>=FLOOR],
                key=lambda k:(fits[k]['score'],k))
    best=elig[0] if elig else BASE
    # Include weak alternatives in margin? Eligibility ensures proposed path
    # is resolvable; ambiguity gate compares with *all* other geometries,
    # including weak nominal/one-path rivals. Negative gap = weak rival wins.
    gap=min(f['score']-fits[best]['score'] for k,f in fits.items() if k!=best)
    fb=fits[BASE];fc=fits[best]
    def pair(idx):
        dirs=list(b.directions(Ds[BASE][idx]@fb['g']))
        bs,be=score(Ds[BASE],Y,R,fb,idx,dirs);cs,ce=score(Ds[best],Y,R,fc,idx,dirs)
        lost=int(np.sum(np.abs(ce)>np.abs(be)+1e-12))
        passed=bool(cs[0]<=bs[0]+1e-12 and .5<=cs[1]<=2 and cs[2]<=bs[2]+1e-12 and lost==0)
        return [bs,cs],lost,passed
    vs,vl,vp=pair(2);hs,hl,hp=pair(3)
    use=bool(elig and best!=BASE and vp and vs[1][2]<vs[0][2]-1e-12)
    robust=bool(use and gap>=GAP)
    return dict(ntrain=n,selected=list(best),eligible=len(elig),profile_gap=float(gap),
                robust_gap=float(GAP),condition=fc['cond'],power=fc['power'],
                enabled=use,enabled_profile=robust,validation=vs,validation_losses=vl,
                held=hs,held_losses=hl,held_candidate_pass=hp,
                strict=[bool(.5<=hs[0][1]<=2),bool(hp),bool(hp if use else .5<=hs[0][1]<=2),
                        bool(hp if robust else .5<=hs[0][1]<=2)],
                final_losses=[hl if use else 0,hl if robust else 0])

def run(case,exe,init,M,C0):
    label,seed,ppm,delay,g0,g1,sigma=case
    rng=np.random.default_rng(seed);digits=rng.integers(0,4,b.ND,dtype=np.uint8)
    noise=rng.normal(size=b.L)*sigma;x=b.tx(digits,init)
    import subprocess
    raw=subprocess.check_output([str(exe),str(ppm),str(delay),str(g0.real),str(g0.imag),str(g1.real),str(g1.imag)],input=digits.tobytes()+noise.tobytes())
    xt=np.frombuffer(raw,'f8',b.N);yt=np.frombuffer(raw,'f8',b.L,offset=b.N*8)
    zt=np.frombuffer(raw,'c16',b.L,offset=(b.N+b.L)*8)
    st=np.frombuffer(raw,'c16',offset=(b.N+b.L)*8+b.L*16).reshape(4,96)
    a,z=b.paths(x,ppm,delay);y=(a*g0+(0 if z is None else z*g1)).real+noise
    base=b.base(y);S=np.array([b.sample(base,g) for g in b.GRID])
    errors=[float(np.max(np.abs(u-v))) for u,v in ((x,xt),(y,yt),(base,zt),(S,st))]
    assert max(errors)<1e-7
    Y=[b.realvec(v)+np.sqrt(b.LOAD)*rng.normal(size=192) for v in st]
    R=sigma*sigma*C0+b.LOAD*np.eye(M.shape[0])
    Ds={(f,d):b.design(*b.paths(x,f,d)) for f in PPM for d in DELAYS}
    arms=[compare(Ds,Y,R,n) for n in (1,2)]
    # Matched held true prediction is not used to select; check actual
    # secondary false activation and geometry agreement only in scorer.
    return dict(label=label,seed=seed,truth=[ppm,delay],true_secondary=bool(abs(g1)>.1),
                source_max_error=errors,arms=arms)

def summarize(rows):
    assert len(rows)==len(CASES)
    out=[]
    for i in range(2):
        arms=[r['arms'][i] for r in rows]
        out.append(dict(train_windows=i+1,strict=np.sum([a['strict'] for a in arms],axis=0).tolist(),
                        active=[r['seed'] for r,a in zip(rows,arms) if a['enabled']],
                        profile_active=[r['seed'] for r,a in zip(rows,arms) if a['enabled_profile']],
                        active_loss=[r['seed'] for r,a in zip(rows,arms) if a['final_losses'][0]],
                        profile_loss=[r['seed'] for r,a in zip(rows,arms) if a['final_losses'][1]],
                        wrong_secondary=[r['seed'] for r,a in zip(rows,arms) if not r['true_secondary'] and a['enabled'] and a['selected'][1]!=0],
                        null_active=[r['seed'] for r,a in zip(rows,arms) if r['label']=='null' and a['enabled']],
                        geometry_exact=sum(a['selected']==r['truth'] for r,a in zip(rows,arms) if r['label']!='null')))
    return out

def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--root',type=Path,default=Path.cwd());a=ap.parse_args()
    setup();t=process_time()
    with TemporaryDirectory() as d:
        exe,init=b.build(a.root.resolve(),Path(d));M=b.noise_operator();C0=M@M.T
        rows=[]
        for case in CASES:
            r=run(case,exe,init,M,C0);rows.append(r);print(json.dumps(r),flush=True)
        print(json.dumps(dict(summary=summarize(rows),cpu_s=process_time()-t)),flush=True)

if __name__=='__main__':main()
