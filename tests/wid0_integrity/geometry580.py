# SPDX-License-Identifier: GPL-3.0-or-later
"""580: bounded public known-Walsh/actual native component geometry fixture.
No decoder EOM, decoded bits, acquisition, field or archived input.
Train static gain and geometry on earlier known chips, validate independently
on later earlier chips, then score fixed held chips on native receiver grid.
"""
import argparse
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from time import process_time
import re
import subprocess
import os
import numpy as np
from scipy.signal import butter, sosfilt, hilbert
from scipy.linalg import cho_factor, cho_solve

FS=9600;N=4096;L=N-2;ND=26;START=256
W=2*np.pi*1800/FS;FO=75.
PPM=(-40,0,40);DELAYS=(0,2,8,19)
BASE=(0,8);SNR=9.;LOAD=1e-7 # injected independent real/imag sampled floor
# Three common timing-corrected known-only windows. Guard IIR correlation
# exactly via cross covariance (not assumed independent).
GRID=[x+4*np.arange(96)+.25 for x in (512,1536,2816)]
CASES=(
 ('static_nominal',5800001,0,8,1+.15j,.6-.3j,.025),
 ('dual',5800101,40,19,1+.15j,.6-.3j,.04),
 ('dual',5800102,-40,19,.8-.2j,-.4+.5j,.1),
 ('close',5800201,40,2,1+.1j,.5+.2j,.04),
 ('close_offgrid',5800202,20,3,.8-.3j,.3+.3j,.12),
 ('single',5800301,-40,0,1-.1j,0j,.04),
 ('single',5800302,0,0,.8+.2j,0j,.12),
 ('weak',5800401,40,19,1+.1j,.03-.02j,.09),
 ('null',5800501,0,0,0j,0j,.1),
 ('null',5800502,40,8,0j,0j,.1),
)
CPP_HEAD=r'''
#include "channel/appe_channel.h"
#include <array>
#include <iostream>
using cplx=std::complex<double>;
constexpr double kCarrierHz=1800, kRolloff=.35;
'''
CPP_MAIN=r'''
int main(int argc,char**argv) {
    if(argc!=7||m110d::walsh_selftest()!=0) return 2;
    constexpr int N=4096,L=N-2,D=26,START=256,FS=9600;
    double ppm=std::stod(argv[1]);int delay=std::stoi(argv[2]);
    cplx g0(std::stod(argv[3]),std::stod(argv[4]));
    cplx g1(std::stod(argv[5]),std::stod(argv[6]));
    std::array<uint8_t,D> d;
    std::vector<double> noise(L);
    if(!std::cin.read((char*)d.data(),D)||!std::cin.read((char*)noise.data(),L*sizeof(double)))return 3;
    std::vector<cplx> chips(N,0.);
    for(int k=0;k<D;++k)for(int j=0;j<32;++j){
        int v=m110d::walsh_scrambler()[(32*k+j)%2048]+m110d::walsh_chip(d[k],false,j);
        chips[START+4*(32*k+j)]=std::polar(1.,2*M_PI*(v%8)/8.);
    }
    auto h=srrc_taps(4,8,.35);
    std::vector<double> tx(N);
    for(int i=0;i<N;++i){
        cplx v(0.);
        for(int k=0;k<int(h.size());++k){
            int j=i+32-k;if(j>=0&&j<N)v+=h[k]*chips[j];
        }
        tx[i]=std::real(v*std::polar(1.,2*M_PI*1800.*i/FS));
    }
    auto raw=appe::resample_clock(tx,FS,ppm,0);
    auto a=appe::analytic(raw);
    if(a.size()<L||delay<0||delay>=L)return 4;
    std::vector<double> y(L);
    for(int i=0;i<L;++i){
        cplx z=g0*a[i]+(i>=delay?g1*a[i-delay]:cplx(0));
        y[i]=std::real(z*std::polar(1.,2*M_PI*75.*i/FS))+noise[i];
    }
    std::cout.write((char*)tx.data(),N*sizeof(double));
    std::cout.write((char*)y.data(),L*sizeof(double));
    appe::Config cfg;cfg.bp_lo_hz=450;cfg.bp_hi_hz=2550;cfg.bp_order=8;
    appe::run_biquads(appe::audio_filter(cfg,FS),y);
    auto v=to_baseband(y,FS,4);
    std::cout.write((char*)v.data(),L*sizeof(cplx));
    // Native Rx::at interpolation rule extracted below, with known fo.
    for(int start:{512,1536,2816})for(int k=0;k<96;++k){
        auto x=sample_native(v,start+4*k+.25);
        std::cout.write((char*)&x,sizeof(cplx));
    }
}
'''

def build(root,out):
    src=root/'third_party/m110-modem/src'
    rx=(src/'m110d/appd_rx.h').read_text();w=(src/'m110d/appd_walsh.h').read_text()
    a=rx.index('inline std::vector<double> srrc_taps')
    z=rx.index('\n}',rx.index('inline std::vector<cplx> to_baseband'))+2
    b=w.index('constexpr int kTriInit');e=w.index('struct WalshInput')
    # Literal native sampling body, with fields bound to known fixture grid.
    i=rx.index('    cplx at(double n) const {');j=rx.index('\n    }',i)+6
    at=rx[i:j].replace('cplx at(double n) const','cplx sample_native(const std::vector<cplx>& y_,double n)')
    at=at.replace('fo_','75.').replace('fs_','9600.')
    code=CPP_HEAD+rx[a:z]+'\nnamespace m110d {\n'+w[b:e]+'\n}\n'+at+'\n'+CPP_MAIN
    exe=out/'native'
    subprocess.run([os.getenv('CXX','g++'),'-std=c++17','-O2','-I',str(src),'-x','c++','-','-o',str(exe)],input=code.encode(),check=True)
    init=list(map(int,re.findall(r'\d+',re.search(r'kTriInit\[159\]\s*=\s*\{([^}]+)\}',w).group(1))))
    assert len(init)==159
    return exe,init

def pulse():
    t=np.arange(-32,33)/4.;b=.35
    h=np.full_like(t,1-b+4*b/np.pi);v=t[t!=0]
    h[t!=0]=(np.sin(np.pi*(1-b)*v)+4*b*v*np.cos(np.pi*(1+b)*v))/(np.pi*v*(1-(4*b*v)**2))
    return h/np.linalg.norm(h)

def tx(digits,initial):
    s=list(initial);scr=[]
    for k in range(ND*32):
        for _ in range(16):s=[s[158]^s[31]]+s[:-1]
        scr.append(4*s[2]+2*s[1]+s[0])
    assert scr[:32]==[5,6,2,1,7,3,1,1,6,0,5,4,0,7,7,0,5,3,1,3,3,2,2,5,5,4,7,3,5,4,3,0]
    Walsh=np.array([[0,0,0,0],[0,4,0,4],[0,0,4,4],[0,4,4,0]])
    # Parentheses matter: modulo integer chip values before phasor.
    chips=np.exp(2j*np.pi*((np.array(scr)+np.tile(Walsh[digits],(1,8)).ravel())%8)/8)
    x=np.zeros(N,dtype=complex);x[START:START+ND*128:4]=chips
    return (np.convolve(x,pulse(),'same')*np.exp(1j*W*np.arange(N))).real

def clock(x,ppm):
    if ppm==0:return x
    ratio=1+ppm*1e-6
    t=np.arange(int((len(x)-1)*ratio)+1)/ratio
    i=np.floor(t).astype(int);f=(t-i)*1024;q=np.floor(f)
    taps=np.arange(-15,17)
    def k(ph):
        d=taps-ph[:,None]/1024
        return np.sinc(d)*np.i0(9*np.sqrt(np.maximum(0,1-(d/16)**2)))/np.i0(9)
    u=(f-q)[:,None]
    return (np.pad(x,(15,16))[i[:,None]+15+taps]*((1-u)*k(q)+u*k(q+1))).sum(1)

SOS=np.vstack([butter(8,f,btype=k,fs=FS,output='sos') for f,k in ((450,'highpass'),(2550,'lowpass'))])
CARRIER=np.exp(-1j*W*np.arange(L))
FREQ=np.exp(2j*np.pi*FO*np.arange(L)/FS)
H=pulse()
def base(x):
    return np.convolve(2*sosfilt(SOS,x)*CARRIER,H,'same')
def sample(y,grid):
    i=np.floor(grid).astype(int);f=grid-i
    return ((1-f)*y[i]+f*y[i+1])*np.exp(-2j*np.pi*FO*grid/FS)
def paths(x,ppm,delay):
    v=clock(x,ppm);a=hilbert(v,1<<(len(v)+8192-1).bit_length())[:L]
    return a*FREQ,np.r_[np.zeros(delay,complex),a[:L-delay]]*FREQ if delay else None
def realvec(x):return np.r_[x.real,x.imag]
def design(a,b):
    ps=[a] if b is None else [a,b]
    # One actual complex gain per path: both real-mixer images linked.
    z=[base(v.real) for v in ps]+[base(-v.imag) for v in ps]
    return [np.column_stack([realvec(sample(v,g)) for v in z]) for g in GRID]

def noise_operator():
    # Exact real linear filter impulse response for full finite recording.
    imp=np.zeros(L);imp[0]=1.;hf=sosfilt(SOS,imp)
    def row(p):
        j=p+32-np.arange(len(H));valid=(j>=0)&(j<L);j=j[valid]
        ix=j[:,None]-np.arange(L)
        return np.sum((2*H[valid]*CARRIER[j])[:,None]*hf[np.maximum(ix,0)]*(ix>=0),axis=0)
    out=[]
    for g in GRID:
        rows=[]
        for q in g:
            p=int(q);f=q-p
            rows.append(((1-f)*row(p)+f*row(p+1))*np.exp(-2j*np.pi*FO*q/FS))
        a=np.array(rows);out.append(np.vstack([a.real,a.imag]))
    M=np.vstack(out)
    rng=np.random.default_rng(5800000);n=rng.normal(size=L)
    np.testing.assert_allclose(M@n,np.concatenate([realvec(sample(base(n),g)) for g in GRID]),rtol=0,atol=1e-10)
    return M

def gls(X,y,R):
    T=cho_solve(cho_factor(R),X).T;V=np.linalg.inv(T@X);K=V@T
    np.testing.assert_allclose(K@X,np.eye(X.shape[1]),atol=1e-9)
    return K@y,V,K

def fit(X,Y,R):
    p=len(Y[0]);Q=R[:p,:p];g,V,K=gls(X[0],Y[0],Q)
    err=Y[0]-X[0]@g;s=float(err@cho_solve(cho_factor(Q),err))
    n=X[0].shape[1]//2
    power=[]
    for i in range(n):
        ix=[i,i+n];power.append(float(g[ix]@g[ix]/np.trace(V[np.ix_(ix,ix)])))
    return dict(g=g,V=V,K=K,score=s+2*len(g),power=power)

def directions(x):
    # Eight fixed correlated projections, from nominal forecast only.
    n=len(x)//2;v=x.copy();q=np.r_[-v[n:],v[:n]]
    for j in range(4):
        mask=np.tile((np.arange(n)//(n//4))==j,2)
        for z in (v*mask,q*mask):
            assert np.linalg.norm(z)>1e-12
            yield z/np.linalg.norm(z)

def score(X,Y,R,f,idx,dirs):
    p=len(Y[0]);s=slice(idx*p,(idx+1)*p);A=X[idx]
    mu=A@f['g'];E=Y[idx]-mu;cross=f['K']@R[:p,s]
    C=R[s,s]+A@f['V']@A.T-A@cross-cross.T@A.T
    a=[]
    for v in dirs:
        e=float(v@E);var=float(v@C@v);assert var>0
        a.append([e,var])
    a=np.array(a);e=a[:,0];var=a[:,1]
    return [float(np.sqrt(np.mean(e*e))),float(np.mean(e*e/var)),float(.5*np.mean(np.log(var)+e*e/var))],e

def run(case,exe,init,M):
    label,seed,ppm,delay,g0,g1,sigma=case
    rng=np.random.default_rng(seed);digits=rng.integers(0,4,ND,dtype=np.uint8)
    noise=rng.normal(size=L)*sigma
    x=tx(digits,init)
    # Actual native component path with known gain only in generator, never predictor.
    args=[str(exe),str(ppm),str(delay),str(g0.real),str(g0.imag),str(g1.real),str(g1.imag)]
    rr=subprocess.check_output(args,input=digits.tobytes()+noise.tobytes())
    xt=np.frombuffer(rr,'f8',N);yt=np.frombuffer(rr,'f8',L,offset=N*8)
    zt=np.frombuffer(rr,'c16',L,offset=(N+L)*8)
    st=np.frombuffer(rr,'c16',offset=(N+L)*8+L*16).reshape(3,96)
    a,z=paths(x,ppm,delay);y=(a*g0+(0 if z is None else z*g1)).real+noise
    b=base(y);S=np.array([sample(b,g) for g in GRID])
    errs=[float(np.max(np.abs(a-b))) for a,b in ((x,xt),(y,yt),(b,zt),(S,st))]
    assert max(errs)<1e-7,errs
    # Independent actual added sampled load; all noise inputs exist only in generator.
    Y=[realvec(zz)+np.sqrt(LOAD)*rng.normal(size=192) for zz in st]
    R=sigma*sigma*(M@M.T)+LOAD*np.eye(M.shape[0])
    Ds={};fits={}
    for f in PPM:
        for d in DELAYS:
            xx=design(*paths(x,f,d));key=(f,d)
            ff=fit(xx,Y,R);Ds[key]=xx;fits[key]=ff
    # Select only from first known segment; strong primary and, if present,
    # strong secondary required. Complexity penalty uses 2k, baseline remains
    # available without selection or strength test. No held tuning.
    elig=[k for k,f in fits.items() if min(f['power'])>=SNR]
    best=min(elig,key=lambda k:fits[k]['score']) if elig else BASE
    fb=fits[BASE];fc=fits[best]
    def pair(idx):
        v=list(directions(Ds[BASE][idx]@fb['g']))
        b,be=score(Ds[BASE],Y,R,fb,idx,v)
        c,ce=score(Ds[best],Y,R,fc,idx,v)
        losses=int(np.sum(np.abs(ce)>np.abs(be)+1e-12))
        passed=bool(c[0]<=b[0]+1e-12 and .5<=c[1]<=2 and c[2]<=b[2]+1e-12 and losses==0)
        return [b,c],losses,passed
    # Validation uses second known segment only; require strict improvement
    # and no direction degradation, no choice on future held segment.
    vs,vl,vp=pair(1);use=bool(elig and best!=BASE and vp and vs[1][2]<vs[0][2]-1e-12)
    hs,hl,hp=pair(2)
    final=hs[1] if use else hs[0]
    return dict(label=label,seed=seed,truth=[ppm,delay],selected=list(best),eligible=len(elig),
        enabled=use,source_max_error=errs,power=fc['power'],validation=vs,validation_losses=vl,
        held=hs,held_losses=hl,held_candidate_pass=hp,held_final=final,
        final_losses=hl if use else 0,
        pass_gate=[bool(.5<=hs[0][1]<=2),bool(hp),bool(hp if use else .5<=hs[0][1]<=2)])

def main():
    a=argparse.ArgumentParser(description=__doc__);a.add_argument('--root',type=Path,default=Path.cwd())
    args=a.parse_args();t=process_time()
    with TemporaryDirectory() as d:
        exe,init=build(args.root.resolve(),Path(d));M=noise_operator()
        for c in CASES:print(json.dumps(run(c,exe,init,M)),flush=True)
    print(json.dumps(dict(cpu_s=process_time()-t)))

if __name__=='__main__':main()
