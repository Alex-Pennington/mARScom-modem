"""565: bounded candidate-blind third-pass raw FIR inversion diagnostic.

Reuse 564's identical raw support. Fixed prior-pilot operator, ridge 0.05 of
tap energy, approximate LLR noise from prior pilot fit (floor 0.02). No
truth, A/B bits, markers, or candidate scores enter the third decoder.
Same FEC/constellation as native variant 0; only frontend differs, not
independent observations or interoperability. Primary erases unqualified
frames; all-observed ablation never treated as a separate independent test.
"""
import argparse
import json
import os
from pathlib import Path
import subprocess
import numpy as np
from scipy.linalg import cho_factor, cho_solve
import payload564 as p

CPP=r'''
#include "appc_tx.h"
#include "tables.h"
#include "fec.h"
#include <algorithm>
#include <cmath>
#include <complex>
#include <iostream>
using namespace appc;
int main() {
  const Mode m{Rate::R6400,Intlv::S};
  const int n=intlv_size(m), nb=info_bits_per_block(m);
  const auto scr=scrambler_frame(4,ScramForm::FiboRight);
  std::vector<float> llr(n);
  for(int k=0;k<n/4;++k) {
    double x,y,v;if(!(std::cin>>x>>y>>v))return 2;
    if(v<=0)continue; // explicit erasure
    double d[16];
    for(int j=0;j<16;++j)d[j]=std::norm(std::complex<double>(x,y)-
        std::complex<double>(map_symbol(m.rate,j,scr[k%kDataLen])));
    for(int i=0;i<4;++i) {
      double z0=1e100,z1=1e100;
      for(int j=0;j<16;++j) {
        if(j&(8>>i))z1=std::min(z1,d[j]);else z0=std::min(z0,d[j]);
      }
      llr[4*k+i]=float(std::clamp((z1-z0)/v,-50.,50.));
    }
  }
  auto bits=conv_decode_tb_r34(deinterleave(llr,intlv_increment(m)),nb);
  for(auto b:bits)std::cout<<int(b);
  std::cout<<"\n";
}
'''

def build(root,out):
    out.mkdir(exist_ok=True,parents=True)
    f=out/'decode565.cpp';f.write_text(CPP)
    src=root/'third_party/m110b-appc/src'
    exe=out/'decode565'
    subprocess.run([os.getenv('CXX','g++'),'-std=c++17','-O3','-pthread','-I'+str(src),
                    *map(str,sorted(src.glob('*.cpp'))),str(f),'-o',str(exe)],check=True)
    return exe

def invert(fr):
    g,y=fr['g'],fr['y'];fit,tr,he=fr['fit']
    # H[n,j] = g[(n+6)-2*j+6] for held n=0..498.
    # Same operator as p.predict; edge columns with poor support receive erasure.
    idx=np.arange(6,505)[:,None]-2*np.arange(256)[None,:]+6
    h=np.where((idx>=0)&(idx<13),g[np.clip(idx,0,12)],0)
    te=float(np.vdot(g,g).real)
    if not np.isfinite(te) or te<=0:return np.zeros((256,3))
    normal=h.conj().T@h
    rhs=h.conj().T@y
    lam=.05*te
    c=cho_factor(normal+lam*np.eye(256),check_finite=True)
    estimate=cho_solve(c,rhs)
    inverse=cho_solve(c,np.eye(256))
    # Diagonal of regularized unbiased gain and approximate thermal covariance.
    # This deliberately does not estimate noise on held payloads or use A/B.
    gain=1-lam*np.real(inverse.diagonal())
    var=np.maximum(.02,1-fit)*te*np.real((inverse-lam*(inverse@inverse)).diagonal())
    keep=(gain>.5)&np.isfinite(var)&(var>0)
    out=np.zeros((256,3));z=estimate[keep]/gain[keep]
    out[keep,0]=z.real;out[keep,1]=z.imag
    out[keep,2]=np.maximum(1e-4,var[keep]/gain[keep]**2)
    return out

def decode(exe,frames,blk,qualified):
    arr=np.zeros((9,256,3));used=0
    for f,fr in frames.items():
        if qualified and min(fr['fit'])<.4:continue
        arr[f-(blk-1)*9]=invert(fr);used+=1
    inp=''.join('%.17g %.17g %.17g\n'%tuple(row) for row in arr.reshape(-1,3))
    r=subprocess.run([str(exe)],input=inp,text=True,capture_output=True,check=True)
    bits=r.stdout.strip();assert len(bits)==6912 and set(bits)<=set('01')
    return bits,used,int((arr[:,:,2]>0).sum())

def scorer(exe):
    def score(ob,ref,tx):
        # Decoder output frozen before truth is accessed for evaluation.
        start,replay,blk,ea,eb=ob['key']
        modes=[decode(exe,ob['frames'],blk,q) for q in (True,False)]
        rt=ref[(blk-1)*6912:blk*6912]
        def err(a,b):return None if len(a)!=6912 or len(b)!=6912 else sum(x!=y for x,y in zip(a,b))
        return dict(start=start,replay=replay,block=blk,markers=[ea,eb],true_block=len(rt)==6912,
            ab_errors=[err(x,rt) for x in ob['bits']],
            third=[dict(used=n,symbols=ns,errors=err(bits,rt),ab_distance=[err(bits,x) for x in ob['bits']])
                for bits,n,ns in modes])
    return score

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--root',type=Path,required=True)
    ap.add_argument('--out',type=Path,required=True)
    ap.add_argument('--traces',type=Path,required=True)
    a=ap.parse_args()
    e=build(a.root.resolve(),a.out.resolve())
    # Verify exact held convolution geometry against the original predictor.
    rng=np.random.default_rng(565)
    g=rng.normal(size=13)+1j*rng.normal(size=13)
    x=rng.normal(size=256)+1j*rng.normal(size=256)
    idx=np.arange(6,505)[:,None]-2*np.arange(256)[None,:]+6
    h=np.where((idx>=0)&(idx<13),g[np.clip(idx,0,12)],0)
    np.testing.assert_allclose(h@x,p.predict(x,g),atol=1e-10,rtol=0)
    p.summarize(a.traces.resolve(),scorer(e))

if __name__=='__main__':main()
