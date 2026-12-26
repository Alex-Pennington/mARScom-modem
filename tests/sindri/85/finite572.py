"""572: exact finite-alphabet likelihood on a short-memory guarded FIR.
No receiver or delivery; fresh synthetic native 6400S codewords.
Compare model-matched Gaussian nuisance, finite max-log and sum-product
on fixed shared support. No decisions about unknown acquired operators.
"""
import argparse
import itertools
import json
import os
from pathlib import Path
import subprocess
from time import process_time
import numpy as np
from scipy.special import logsumexp
import marginal571 as m
import coverage570 as c
import bracket568 as b

CPP=r'''
#include "tables.h"
#include "appc_tx.h"
#include "fec.h"
#include <algorithm>
#include <cmath>
#include <iostream>
#include <iomanip>
#include <string>
using namespace appc;
int main(int argc,char**argv) {
  const Mode m{Rate::R6400,Intlv::S};
  if(argc==2 && std::string(argv[1])=="--points") {
    std::cout<<std::setprecision(17);
    for(auto z:qam_points(m.rate))std::cout<<z.real()<<" "<<z.imag()<<"\n";
    return 0;
  }
  if(argc!=1)return 2;
  const auto scr=scrambler_frame(4,ScramForm::FiboRight);
  std::vector<float> llr(intlv_size(m));
  for(size_t k=0;k<llr.size()/4;++k) {
    double score[16];
    for(double &v:score)if(!(std::cin>>v)||!std::isfinite(v))return 2;
    for(int i=0;i<4;++i) {
      double z0=-1e300,z1=-1e300;
      for(int j=0;j<16;++j) {
        double v=score[j^scr[k%kDataLen]];
        if(j&(8>>i))z1=std::max(z1,v);else z0=std::max(z0,v);
      }
      llr[4*k+i]=float(std::clamp(z0-z1,-50.,50.));
    }
  }
  auto bits=conv_decode_tb_r34(deinterleave(llr,intlv_increment(m)),info_bits_per_block(m));
  for(auto b:bits)std::cout<<int(b);
  std::cout<<"\n";
}
'''

def build(root,out):
    out.mkdir(parents=True,exist_ok=True)
    f=out/'decode572.cpp';f.write_text(CPP)
    src=root/'third_party/m110b-appc/src';exe=out/'decode572'
    subprocess.run([os.getenv('CXX','g++'),'-std=c++17','-O3','-pthread','-I'+str(src),
                    *map(str,sorted(src.glob('*.cpp'))),str(f),'-o',str(exe)],check=True)
    p=np.loadtxt(subprocess.check_output([str(exe),'--points'],text=True).splitlines())
    points=p[:,0]+1j*p[:,1]
    assert len(points)==16 and abs(np.mean(abs(points)**2)-m.ENERGY)<1e-14
    return exe,points

def factors(H,y,p,var):
    # At most 2 prior positions per observed row. Each row assigned once to
    # its latest nonzero column. Zero rows are constant across all paths.
    n=H.shape[1];K=len(p);L=2
    coords=np.indices((K,)*(L+1))
    F=np.zeros((n,)+(K,)*(L+1))
    for row,z in zip(H,y):
        ix=np.flatnonzero(row)
        if not len(ix):continue
        k=ix[-1]
        assert k-ix[0]<=L
        pred=sum(row[j]*p[coords[L-k+j]] for j in ix)
        F[k]-=abs(z-pred)**2/var
    F-=F.max(axis=(1,2,3),keepdims=True)
    return F

def infer(F,summer=False):
    # State last two symbol labels: [a,b] -> [b,c].
    # First two dummy positions fixed, never present in observation factors.
    n,K,*_=F.shape
    A=np.full((n+1,K,K),-np.inf);A[0,0,0]=0
    B=np.zeros_like(A)
    reduce=logsumexp if summer else np.max
    for k in range(n):
        A[k+1]=reduce(A[k,:,:,None]+F[k],axis=0)
        A[k+1]-=A[k+1].max()
    for k in range(n-1,-1,-1):
        B[k]=reduce(F[k]+B[k+1][None,:,:],axis=2)
        B[k]-=B[k].max()
    score=np.array([reduce(A[k,:,:,None]+F[k]+B[k+1][None,:,:],axis=(0,1))
                    for k in range(n)])
    score-=score.max(axis=1,keepdims=True)
    return score

def verify():
    rng=np.random.default_rng(572)
    p=np.array([1,-1,1j,-1j]);n=4
    H=np.zeros((7,n),complex)
    H[0,:2]=[1,.8j];H[1,1:4]=[1,-1,.3]
    H[2,1:3]=[.2,1j];H[3,2:]=[1,-1];H[4,0]=1
    y=rng.normal(size=len(H))+1j*rng.normal(size=len(H))
    labels=np.array(list(itertools.product(range(len(p)),repeat=n)))
    direct=-np.sum(abs(y[:,None]-H@p[labels].T)**2,axis=0)/.2
    for summer in (False,True):
        reduce=logsumexp if summer else np.max
        ref=np.array([[reduce(direct[labels[:,j]==k]) for k in range(len(p))] for j in range(n)])
        ref-=ref.max(axis=1,keepdims=True)
        np.testing.assert_allclose(infer(factors(H,y,p,.2),summer),ref,atol=1e-11,rtol=0)
        np.testing.assert_allclose(infer(factors(H*0,y,p,.2),summer),0,atol=1e-11,rtol=0)

def decode(e,s):
    inp=''.join(' '.join('%.17g'%v for v in row)+'\n' for row in s.reshape(-1,16))
    out=subprocess.check_output([str(e)],input=inp,text=True).strip()
    assert len(out)==6912 and set(out)<=set('01')
    return out

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--root',required=True,type=Path);ap.add_argument('--out',required=True,type=Path)
    a=ap.parse_args();verify()
    root=a.root.resolve();out=a.out.resolve()
    tx=c.build(root,out/'tx');gauss=m.d.build(root,out/'gauss');e,p=build(root,out/'finite')
    t=process_time()
    for seed in (5720001,5720002,5720003):
        raw=subprocess.check_output([str(tx),str(seed)],text=True).splitlines()
        ref=raw[0];xy=np.array([list(map(float,line.split())) for line in raw[1:]])
        x=(xy[:,0]+1j*xy[:,1]).reshape(9,256)
        for k,which in enumerate(('well','near-null','rank-loss')):
            rng=np.random.default_rng(seed+100*(k+1))
            g=[];f=[]
            for j in range(9):
                H=b.hmat(m.shape(which,j,rng));y=H@x[j]
                # Exactly the same noise draw used by 571 arm.
                clone=np.random.default_rng();clone.bit_generator.state=rng.bit_generator.state
                z=y+(clone.normal(size=len(y))+1j*clone.normal(size=len(y)))*np.sqrt(m.VAR/2)
                aa,_=m.frame(H,x[j],rng);assert clone.bit_generator.state==rng.bit_generator.state
                g.append(aa)
                fs=[]
                for obs in (y,z):
                    F=factors(H,obs,p,m.VAR)
                    fs.extend([infer(F,False),infer(F,True)])
                # no selected paths or candidate information
                f.append(fs)
            g=np.array(g).transpose(1,0,2,3);f=np.array(f).transpose(1,0,2,3)
            for drops in ((),(8,),(7,8)):
                go=g.copy();fo=f.copy();go[:,list(drops)]=0;fo[:,list(drops)]=0
                words=[b.decode(gauss,v) for v in go]+[decode(e,v) for v in fo]
                err=[sum(a!=b for a,b in zip(w,ref)) for w in words]
                print(json.dumps(dict(seed=seed,geometry=which,drops=drops,errors=err)),flush=True)
    print(json.dumps({'cpu_s':process_time()-t}))

if __name__=='__main__':main()
