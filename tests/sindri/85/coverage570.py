"""570: deterministic exact-operator full/erased coverage control.

Public synthetic codewords; no receiver, acquired waveform, truth-based
admission, or rerun of a previous panel. Native variant-0 TX map/FEC and
565's decoder. Separates ideal-symbol erasures, ridge inversion and exact
least squares in noiseless guarded FIR (fresh tiny grids) with a noisy
positive/negative control. SVD is an oracle diagnostic, not a receiver fix.
"""
import argparse
import json
from pathlib import Path
import subprocess
import os
import numpy as np
import bracket568 as b

CPP=r'''
#include "appc_tx.h"
#include "tables.h"
#include "fec.h"
#include <random>
#include <iostream>
#include <iomanip>
using namespace appc;
int main(int argc,char**argv){
  if(argc!=2)return 2;
  const Mode m{Rate::R6400,Intlv::S};
  std::mt19937 rng(std::stoul(argv[1]));
  std::vector<uint8_t> bits(info_bits_per_block(m));
  for(auto &v:bits){v=rng()&1;std::cout<<int(v);}std::cout<<"\n";
  auto ch=interleave(conv_encode_tb_r34(bits),intlv_increment(m));
  auto scr=scrambler_frame(4,ScramForm::FiboRight);
  std::cout<<std::setprecision(17);
  for(size_t k=0;k<ch.size();k+=4){
    int v=0;for(size_t j=0;j<4;++j)v=(v<<1)|ch[k+j];
    auto z=map_symbol(m.rate,v,scr[(k/4)%kDataLen]);
    std::cout<<z.real()<<" "<<z.imag()<<"\n";
  }
}
'''

def build(root,out):
    out.mkdir(parents=True,exist_ok=True)
    f=out/'tx570.cpp';f.write_text(CPP)
    src=root/'third_party/m110b-appc/src'
    exe=out/'tx570'
    subprocess.run([os.getenv('CXX','g++'),'-std=c++17','-O3','-pthread','-I'+str(src),
                   *map(str,sorted(src.glob('*.cpp'))),str(f),'-o',str(exe)],check=True)
    return exe

def shape(which,f):
    g=np.zeros(13,complex)
    if which=='well':
        g[6]=1;g[5]=.45;g[7]=.22j;g[8]=.25*np.exp(.08j*f);g[4]=.15
    elif which=='near-null':
        g[6]=1;g[8]=-.98*np.exp(.003j*f);g[5]=.03;g[7]=.035j;g[9]=.015
    else:
        # Exact rank loss on even-only sampled grid after guards.
        g[6]=1;g[8]=-1
    return g/np.linalg.norm(g)

def frame_experiment(H,x,rng):
    # Known exact operator and fixed fresh noise, no candidate/truth supplied
    # to either inversion except to synthesize y and independent ideal LLR.
    y=H@x
    noise=(rng.normal(size=len(y))+1j*rng.normal(size=len(y)))*.02/np.sqrt(2)
    # Fixed rank/SVD tolerance; no post-hoc adjustment. Approx covariance of
    # unregularized solution with known thermal noise floor (not calibrated
    # for genuine model errors).
    u,s,vh=np.linalg.svd(H,full_matrices=False)
    good=s>s[0]*1e-8
    inv=(vh[good].conj().T/s[good])@u[:,good].conj().T
    gain=np.real(np.sum(inv*H.T,axis=1))
    cov=.0004*np.sum(abs(inv)**2,axis=1)
    def ls(z):
        v=inv@z;keep=(gain>.999)&np.isfinite(cov)
        a=np.zeros((256,3));a[keep,0]=v[keep].real;a[keep,1]=v[keep].imag
        a[keep,2]=np.maximum(1e-4,cov[keep])
        return a
    ideal=np.column_stack([x.real,x.imag,np.full(256,.02)])
    # Given operator, fixed nominal 0.98 pilot fit gives 565 variance floor.
    return [ideal,b.inversion(H,y,.98),ls(y),b.inversion(H,y+noise,.98),ls(y+noise)],int(good.sum())

def main():
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument('--root',required=True,type=Path);a.add_argument('--out',required=True,type=Path)
    a.add_argument('--decoder',required=True,type=Path);a=a.parse_args()
    exe=build(a.root.resolve(),a.out.resolve())
    for seed in (5700001,5700002,5700003):
        raw=subprocess.check_output([str(exe),str(seed)],text=True).splitlines()
        ref=raw[0];z=np.array([list(map(float,x.split())) for x in raw[1:]])
        x=(z[:,0]+1j*z[:,1]).reshape(9,256)
        for k,which in enumerate(('well','near-null','rank-loss')):
            rng=np.random.default_rng(seed+((k+1)*100))
            arms=[];ranks=[]
            for f in range(9):
                arr,rank=frame_experiment(b.hmat(shape(which,f)),x[f],rng)
                arms.append(arr);ranks.append(rank)
            arms=np.array(arms).transpose(1,0,2,3)
            # Frozen full support and one/two contiguous omissions. No
            # claim that these mimic a specific native residual's pattern.
            for drops in ((),(8,),(7,8)):
                obs=arms.copy();obs[:,list(drops)]=0
                words=[b.decode(a.decoder.resolve(),arr) for arr in obs]
                err=[sum(c!=d for c,d in zip(w,ref)) for w in words]
                print(json.dumps(dict(seed=seed,geometry=which,drops=drops,ranks=ranks,
                    symbols=[int((arr[:,:,2]>0).sum()) for arr in obs],errors=err)),flush=True)
if __name__=='__main__':main()
