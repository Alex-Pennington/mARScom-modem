"""574: exact native 6400S code identifiability on guarded support.
Compute GF(2) rank of visible code-bit equations, not Viterbi output.
No payload panel. Native encoder impulse basis; independent analytic tap
matrix cross-check. A null witness proves two distinct TX information
words with identical observed code bits; known scrambler/map preserve this.
For rank-loss, visible-bit equality is sufficient for ambiguity, not a
claim all visible symbols can actually be solved independently.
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
import marginal571 as m

CPP=r'''
#include "tables.h"
#include "fec.h"
#include <iostream>
#include <string>
using namespace appc;
int main(int argc,char**argv){
  const Mode m{Rate::R6400,Intlv::S};
  int n=info_bits_per_block(m),sz=intlv_size(m),inc=intlv_increment(m);
  if(argc==2 && std::string(argv[1])=="--encode"){
    std::string s;
    if(!(std::cin>>s)||int(s.size())!=n)return 2;
    std::vector<uint8_t> a(n);
    for(int k=0;k<n;++k){if(s[k]!='0'&&s[k]!='1')return 2;a[k]=s[k]-'0';}
    for(auto v:interleave(conv_encode_tb_r34(a),inc))std::cout<<int(v);
    std::cout<<"\n";return 0;
  }
  if(argc!=1)return 2;
  std::cout<<n<<" "<<sz<<" "<<inc<<"\n";
  std::vector<uint8_t> a(n);
  for(int k=0;k<n;++k){
    a[k]=1;auto e=interleave(conv_encode_tb_r34(a),inc);a[k]=0;
    for(int j=0;j<sz;++j)if(e[j])std::cout<<j<<" ";
    std::cout<<"\n";
  }
}
'''

def build(root,out):
    out.mkdir(parents=True,exist_ok=True)
    f=out/'rank574.cpp';f.write_text(CPP)
    src=root/'third_party/m110b-appc/src';exe=out/'rank574'
    subprocess.run([os.getenv('CXX','g++'),'-std=c++17','-O3','-pthread','-I'+str(src),
        *map(str,sorted(src.glob('*.cpp'))),str(f),'-o',str(exe)],check=True)
    raw=subprocess.check_output([str(exe)],text=True).splitlines()
    n,sz,inc=map(int,raw[0].split());assert len(raw)==n+1 and (n,sz)==(6912,9216)
    native=[0]*sz
    for k,line in enumerate(raw[1:]):
        for j in map(int,line.split()):native[j]|=1<<k
    # Derive each equation directly from tail-biting delayed taps,
    # puncture and modular interleaver; compare every native row.
    analytic=[0]*sz;j=0;puncture=(1,1,1,0,0,1)
    for k in range(n):
        for a,taps in enumerate(((0,2,3,5,6),(0,1,2,3,6))):
            if puncture[(2*k+a)%6]:
                analytic[j*inc%sz]=sum(1<<((k+6-d)%n) for d in taps);j+=1
    assert j==sz and analytic==native
    return exe,n,sz,native,inc

def rank(rows,n):
    # Highest-bit pivot echelon. Free bit -> one nonzero null witness.
    piv={}
    for row in rows:
        while row:
            k=row.bit_length()-1
            if k not in piv:piv[k]=row;break
            row^=piv[k]
    if len(piv)==n:return n,0
    free=next(k for k in range(n) if k not in piv)
    v=1<<free
    for k,r in sorted(piv.items()):
        if (r&v).bit_count()%2:v|=1<<k
    assert v and all((row&v).bit_count()%2==0 for row in rows)
    return len(piv),v

def verify():
    r,v=rank([0b11,0b110],3);assert r==2 and v==7
    assert rank([1,2,4],3)==(3,0)
    # Enumerated solution count for a rank-deficient four-bit matrix.
    rows=[0b101,0b1101,0b1000]
    r,v=rank(rows,4)
    assert sum(all((a&x).bit_count()%2==0 for a in rows) for x in range(16))==2**(4-r)

def encode(e,x,n):
    s=''.join('1' if x>>j&1 else '0' for j in range(n))
    a=subprocess.check_output([str(e),'--encode'],input=s+'\n',text=True).strip()
    assert len(a)==9216 and set(a)<=set('01')
    return np.array([v=='1' for v in a])

def main():
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument('--root',type=Path,required=True);a.add_argument('--out',type=Path,required=True)
    a=a.parse_args();verify();e,n,sz,rows,inc=build(a.root.resolve(),a.out.resolve())
    # Independent native random information word check, distinct from 570–572.
    rng=np.random.default_rng(5740001)
    x=int.from_bytes(rng.bytes(n//8),'little')
    tx=encode(e,x,n)
    np.testing.assert_equal(tx,[bool((r&x).bit_count()%2) for r in rows])
    start=process_time()
    for which in ('ideal','well','near-null','rank-loss'):
        if which=='ideal':support=np.ones((9,256),bool)
        else:
            support=[];ranks=[]
            for f in range(9):
                H=b.hmat(m.shape(which,f,rng));keep=np.any(H!=0,axis=0);support.append(keep)
                _,s,_=m.svd(H);ranks.append(len(s))
            support=np.asarray(support)
            if which!='rank-loss':assert ranks==[int(k.sum()) for k in support]
        for drops in ((),(8,),(7,8),(0,1),(3,4),(0,8)):
            vis=support.copy();vis[list(drops)]=False
            mask=np.repeat(vis.ravel(),4);sub=[r for r,k in zip(rows,mask) if k]
            r,v=rank(sub,n)
            wd=0;cd=0
            if v:
                # Explicit distinct random word and xor-null mate checked
                # with native encoder, not just the analytic generator.
                alt=encode(e,x^v,n);assert np.array_equal(tx[mask],alt[mask])
                wd=v.bit_count();cd=int(np.sum(tx!=alt));assert wd>0 and cd>0
            print(json.dumps(dict(geometry=which,drops=drops,visible=int(mask.sum()),
                rank=r,nullity=n-r,witness_info_bits=wd,witness_coded_bits=cd)),flush=True)
    print(json.dumps(dict(cpu_s=process_time()-start,interleave_increment=inc)))

if __name__=='__main__':main()
