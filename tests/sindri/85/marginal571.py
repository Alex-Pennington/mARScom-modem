"""571: observable-subspace Gaussian nuisance marginal, guarded FIR only.

No acquired waveform or EOM decisions. Fresh deterministic codewords and
exact operators, identical whole-frame omissions. Conditional marginal
uses known operator and thermal variance; no A/B, truth or fitted noise.
This is an approximation (Gaussian other-symbol nuisance), not an
independent payload validation or native receiver change.
"""
import argparse
import json
import os
from pathlib import Path
import subprocess
from time import process_time
import numpy as np
import coverage570 as c
import bracket568 as b
import rawdecode565 as d

VAR=.0004
# Uniform native 6400 constellation: 12 outer points, 4 inner points.
# C++ float constants from qam_points(R6400); all labels scrambled by XOR.
OUTER=float(np.float32(.866025))**2+.25
INNER=2*float(np.float32(.258819))**2
ENERGY=(8*OUTER+4+4*INNER)/16
RANK_TOL=1e-8

def svd(H):
    u,s,vh=np.linalg.svd(H,full_matrices=False)
    keep=s>s[0]*RANK_TOL if len(s) and s[0]>0 else np.zeros(len(s),bool)
    return u[:,keep],s[keep],vh[keep]

def marginal(U,s,VH,y,n):
    """E[x|y] and conditional likelihood excluding target symbol prior.

    Cpost=E*(I-P)+V diag(E*n/(n+E*s²)) V^H.
    gain_i=1-Cpost_ii/E; mean=m_i/gain_i, var=Cpost_ii/gain_i.
    No evidence when gain=0; retain uncertainty of all nullspace energy.
    """
    ncol=VH.shape[1]
    a=np.zeros((ncol,3))
    if len(s)==0:return a,np.ones(ncol),np.zeros(ncol)
    W=abs(VH)**2
    null=np.clip(1-W.sum(axis=0),0,1)
    q=n/(n+ENERGY*s*s)
    post=ENERGY*(null+q@W)
    gain=(1-q)@W
    assert np.all(gain>=-1e-12) and np.all(gain<=1+1e-12)
    np.testing.assert_allclose(post/ENERGY+gain,1,atol=2e-12,rtol=0)
    m=VH.conj().T@((ENERGY*s/(n+ENERGY*s*s))*(U.conj().T@y))
    use=gain>1e-12
    z=m[use]/gain[use]
    a[use,0]=z.real;a[use,1]=z.imag
    a[use,2]=np.maximum(1e-4,post[use]/gain[use])
    return a,null,gain

def verify():
    rng=np.random.default_rng(571)
    H=rng.normal(size=(6,5))+1j*rng.normal(size=(6,5))
    H[:,4]=0
    H[:,3]=H[:,0]+.4*H[:,1]
    y=rng.normal(size=6)+1j*rng.normal(size=6)
    U,s,VH=svd(H);a,null,gain=marginal(U,s,VH,y,VAR)
    assert a[-1,2]==0 and abs(null[-1]-1)<1e-12
    for i in range(4):
        h=H[:,i]
        others=np.delete(H,i,axis=1)
        R=VAR*np.eye(len(y))+ENERGY*others@others.conj().T
        wh=np.linalg.solve(R,h)
        prec=np.vdot(h,wh).real
        mean=np.vdot(wh,y)/prec
        np.testing.assert_allclose(a[i,:2],[mean.real,mean.imag],rtol=1e-9,atol=1e-10)
        np.testing.assert_allclose(a[i,2],max(1e-4,1/prec),rtol=1e-8,atol=1e-10)
    u,s,v=svd(np.zeros((6,5),complex))
    a,_,_=marginal(u,s,v,y,VAR)
    assert not np.any(a)

def shape(which,f,rng):
    # Independent operator draws around predeclared families, preserve exact
    # rank-loss support. Common phase and small tap phase perturbations do
    # not use decoded symbols. Perturb only nonzero taps (new realization).
    g=c.shape(which,f).copy()
    if which!='rank-loss':
        g*=1+.025*rng.normal(size=13)+.02j*rng.normal(size=13)
    g*=np.exp(1j*rng.uniform(-np.pi,np.pi))
    return g/np.linalg.norm(g)

def frame(H,x,rng):
    y=H@x
    z=y+(rng.normal(size=len(y))+1j*rng.normal(size=len(y)))*np.sqrt(VAR/2)
    U,s,VH=svd(H)
    inv=(VH.conj().T/s)@U.conj().T
    identifiable=(abs(VH)**2).sum(axis=0)
    var=VAR*np.sum(abs(inv)**2,axis=1)
    def hard_ls(obs):
        u=inv@obs;keep=(identifiable>.999)&np.isfinite(var)
        out=np.zeros((len(x),3));out[keep,0]=u[keep].real;out[keep,1]=u[keep].imag
        out[keep,2]=np.maximum(1e-4,var[keep])
        return out
    mn,nul,g=marginal(U,s,VH,y,VAR)
    mt,_,_=marginal(U,s,VH,z,VAR)
    ideal=np.column_stack([x.real,x.imag,np.full(len(x),.02)])
    return [ideal,b.inversion(H,y,.98),hard_ls(y),mn,b.inversion(H,z,.98),hard_ls(z),mt],{
        'rank':len(s),'null_trace':float(nul.sum()),'partial':int(np.sum((nul>1e-8)&(nul<1-1e-8))),
        'exact_null':int(np.sum(g<=1e-12))}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--root',type=Path,required=True)
    p.add_argument('--out',type=Path,required=True)
    args=p.parse_args()
    verify()
    root=args.root.resolve();out=args.out.resolve()
    tx=c.build(root,out/'tx');decoder=d.build(root,out/'decoder')
    start=process_time()
    for seed in (5710001,5710002,5710003):
        raw=subprocess.check_output([str(tx),str(seed)],text=True).splitlines()
        ref=raw[0];xy=np.array([list(map(float,line.split())) for line in raw[1:]])
        x=(xy[:,0]+1j*xy[:,1]).reshape(9,256)
        for k,which in enumerate(('well','near-null','rank-loss')):
            rng=np.random.default_rng(seed+100*(k+1))
            a=[];diag=[]
            for f in range(9):
                H=b.hmat(shape(which,f,rng))
                ar,di=frame(H,x[f],rng);a.append(ar);diag.append(di)
            a=np.array(a).transpose(1,0,2,3)
            for drops in ((),(8,),(7,8)):
                obs=a.copy();obs[:,list(drops)]=0
                words=[b.decode(decoder,arm) for arm in obs]
                errors=[sum(v!=w for v,w in zip(bits,ref)) for bits in words]
                print(json.dumps(dict(seed=seed,geometry=which,drops=drops,rank=[di['rank'] for di in diag],
                    partial=sum(di['partial'] for di in diag),fully_unobservable=sum(di['exact_null'] for di in diag),
                    symbols=[int((arm[:,:,2]>0).sum()) for arm in obs],errors=errors)),flush=True)
    print(json.dumps({'cpu_s':process_time()-start,'energy':ENERGY}))

if __name__=='__main__':main()
