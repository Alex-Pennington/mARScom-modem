"""568: noncausal known-pilot bridge, diagnostic only (no delivery).

On 564 captured raw data, use the subsequent known pilot shape (the
prior shape of the next frame) as a deliberately noncausal upper test of
within-frame channel interpolation. No data or truth fits the operator.
Only shared raw support and frames for which both prior/following shapes
were exported. Compare with same-support strict prior. Not a deployable
or independent payload guard and not a new held-out waveform panel.
"""
import argparse
from pathlib import Path
import numpy as np
import payload564 as p
import rawdecode565 as d
from scipy.linalg import cho_factor,cho_solve
import subprocess

N=256
def hmat(g):
    idx=np.arange(6,505)[:,None]-2*np.arange(N)[None,:]+6
    return np.where((idx>=0)&(idx<13),g[np.clip(idx,0,12)],0)

def shift(g,lag):
    # Place next shape on prior base; never wrap beyond 13-tap support.
    idx=np.arange(13)-lag
    keep=(idx>=0)&(idx<13)
    v=np.zeros(13,complex);v[keep]=g[idx[keep]]
    lost=1-np.vdot(v,v).real/max(np.vdot(g,g).real,1e-30)
    return v,float(lost)

def interp(f,nxt):
    # Shape anchors at the center of known probes, 287 symbols apart:
    # previous center = -16, following center = 271 relative to frame.
    # Guarded data samples at n/2 (6..504). Same 499 observations.
    lag=nxt['base']-f['base']
    q,lost=shift(nxt['g'],lag)
    if abs(lag)>4 or lost>.10:return None
    t=(np.arange(6,505)/2+16)/287
    return (1-t[:,None])*hmat(f['g'])+t[:,None]*hmat(q)

def inversion(H,y,fit):
    # Same ridge, variance floor and weak-gain erasure as 565; use average
    # column energy (edge partial support) only to set a finite operator scale.
    normal=H.conj().T@H
    # Expected total two-phase raw energy per symbol, averaged over the
    # same shared support (edge columns are partly observed).
    te=float(np.mean(normal.diagonal().real))
    if not np.isfinite(te) or te<=0:return np.zeros((256,3))
    lam=.05*te;c=cho_factor(normal+lam*np.eye(256),check_finite=True)
    inverse=cho_solve(c,np.eye(256))
    estimate=cho_solve(c,H.conj().T@y)
    gain=1-lam*np.real(inverse.diagonal())
    var=np.maximum(.02,1-fit)*te*np.real((inverse-lam*(inverse@inverse)).diagonal())
    keep=(gain>.5)&np.isfinite(var)&(var>0)
    out=np.zeros((256,3));z=estimate[keep]/gain[keep]
    out[keep,0]=z.real;out[keep,1]=z.imag
    out[keep,2]=np.maximum(1e-4,var[keep]/gain[keep]**2)
    return out

def decode(exe,arr):
    inp=''.join('%.17g %.17g %.17g\n'%tuple(row) for row in arr.reshape(-1,3))
    r=subprocess.run([str(exe)],input=inp,text=True,capture_output=True,check=True)
    bits=r.stdout.strip();assert len(bits)==6912 and set(bits)<=set('01')
    return bits

def scorer(exe):
    def score(ob,ref,tx):
        start,replay,blk,ea,eb=ob['key'];frames=ob['frames']
        arr=[np.zeros((9,N,3)),np.zeros((9,N,3))]
        ss=np.zeros((2,3,2));en=np.zeros(2);n=0
        for f,fr in sorted(frames.items()):
            if f+1 not in frames:continue
            later=frames[f+1]
            # Same qualification plus following probe full fit, frozen.
            if min(fr['fit'])<.4 or later['fit'][0]<.4:continue
            G=interp(fr,later)
            if G is None:continue
            H=hmat(fr['g']);y=fr['y'];j=f-(blk-1)*9
            for i,J in enumerate((H,G)):
                # Identical frame set and data-blind inversions.
                arr[i][j]=inversion(J,y,fr['fit'][0])
            n+=1
            cuts=(slice(0,249),slice(249,499));v=[fr['a'],fr['b'],tx.get(f,np.array([]))]
            en+=np.array([np.vdot(y[s],y[s]).real for s in cuts])
            for i,J in enumerate((H,G)):
                for k,x in enumerate(v):
                    if len(x)==0:continue
                    res=y-J@x
                    ss[i,k]+=np.array([np.vdot(res[s],res[s]).real for s in cuts])
        # Primary: independent algorithm only, no A/B codeword input.
        words=[decode(exe,a) for a in arr] if n else []
        rt=ref[(blk-1)*6912:blk*6912]
        def err(a,b):return None if len(a)!=6912 or len(b)!=6912 else sum(x!=y for x,y in zip(a,b))
        reductions=[]
        for i in range(2):
            reductions.append([(1-ss[i,k]/en).tolist() if n and (k==2 and len(rt)==6912 or k<2 and ob['bits'][k]!='-') else None for k in range(3)])
        return dict(start=start,replay=replay,block=blk,markers=[ea,eb],
            true_block=len(rt)==6912,ab_errors=[err(x,rt) for x in ob['bits']],
            n=n,reduction=reductions,third_errors=[err(x,rt) for x in words])
    return score

def main():
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument('--traces',required=True,type=Path);a.add_argument('--decoder',required=True,type=Path)
    a=a.parse_args()
    # Integer shift check and same-support no-shift convolution.
    rng=np.random.default_rng(568)
    g=rng.normal(size=13)+1j*rng.normal(size=13)
    x=rng.normal(size=N)+1j*rng.normal(size=N)
    np.testing.assert_allclose(hmat(g)@x,p.predict(x,g),atol=1e-10,rtol=0)
    z,l=shift(np.ones(13),2)
    np.testing.assert_equal(z[:2],0);np.testing.assert_equal(z[2:],1)
    p.summarize(a.traces.resolve(),scorer(a.decoder.resolve()))

if __name__=='__main__':main()
