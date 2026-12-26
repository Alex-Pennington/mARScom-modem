"""575: test known adjacent pilot edge observation feasibility (synthetic).
Do not change native raw guard/admission. Exact known FIR/probe model
only, plus fixed pilot-subtraction mismatch controls; no native EOM.
Fresh 2 codewords; compare same noise/data support to prior-only edges,
both edges and mismatched pilot subtraction. Edge observations allowed
only in this generative fixture, not in acquired recordings.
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
import rank574 as r

PROBE_CPP=r'''
#include "tables.h"
#include <iostream>
#include <iomanip>
using namespace appc;
int main(){
 std::cout<<std::setprecision(17);
 for(auto i:kProbePlus){auto z=psk8(i);std::cout<<z.real()<<" "<<z.imag()<<"\n";}
}
'''

def probe(root,out):
    out.mkdir(parents=True,exist_ok=True)
    f=out/'probe575.cpp';f.write_text(PROBE_CPP)
    src=root/'third_party/m110b-appc/src';exe=out/'probe575'
    subprocess.run([os.getenv('CXX','g++'),'-std=c++17','-O3','-pthread','-I'+str(src),
                    *map(str,sorted(src.glob('*.cpp'))),str(f),'-o',str(exe)],check=True)
    p=np.loadtxt(subprocess.check_output([str(exe)],text=True).splitlines())
    assert p.shape==(31,2)
    return p[:,0]+1j*p[:,1]

def op(g,ns,js):
    idx=ns[:,None]-2*js[None,:]+6
    return np.where((idx>=0)&(idx<13),g[np.clip(idx,0,12)],0)

def subtract_model(g,pr,po):
    ns=np.arange(511)
    H=op(g,ns,np.arange(256))
    P=op(g,ns,np.arange(-31,0))@pr
    Q=op(g,ns,np.arange(256,287))@po
    np.testing.assert_allclose(H[6:505],b.hmat(g),atol=0,rtol=0)
    assert not np.any(P[6:]) and not np.any(Q[:505])
    return H,P,Q

def verify():
    rng=np.random.default_rng(575)
    g=rng.normal(size=13)+1j*rng.normal(size=13)
    x=rng.normal(size=256)+1j*rng.normal(size=256)
    pr=rng.normal(size=31)+1j*rng.normal(size=31)
    po=rng.normal(size=31)+1j*rng.normal(size=31)
    H,P,Q=subtract_model(g,pr,po)
    full=np.r_[pr,x,po]
    z=np.zeros(2*len(full)-1,complex);z[::2]=full
    y=np.convolve(z,g,'same')[62:573]
    np.testing.assert_allclose(H@x+P+Q,y,atol=1e-12,rtol=0)

def infer(H,y):
    U,s,VH=m.svd(H)
    v,_,_=m.marginal(U,s,VH,y,m.VAR)
    return v,int(len(s))

def main():
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument('--root',type=Path,required=True);a.add_argument('--out',type=Path,required=True)
    a=a.parse_args();verify();root=a.root.resolve();out=a.out.resolve()
    tx=c.build(root,out/'tx');decoder=m.d.build(root,out/'gauss');p=probe(root,out/'probe')
    _,nb,_,rows,_=r.build(root,out/'rank')
    t=process_time()
    # Arms: guarded, preceding-only exact subtraction, both exact;
    # both with 15deg pilot-phase error and both with sign error (decoy).
    regions=(slice(6,505),slice(0,505),slice(0,511),slice(0,511),slice(0,511))
    mismatches=(1+0j,1+0j,1+0j,np.exp(1j*np.pi/12),-1+0j)
    for seed in (5750001,5750002):
        raw=subprocess.check_output([str(tx),str(seed)],text=True).splitlines()
        ref=raw[0];xy=np.array([list(map(float,line.split())) for line in raw[1:]])
        x=(xy[:,0]+1j*xy[:,1]).reshape(9,256)
        for k,which in enumerate(('well','near-null','rank-loss')):
            rng=np.random.default_rng(seed+100*(k+1))
            arms=[];ranks=[];seen=[]
            for f in range(9):
                g=m.shape(which,f,rng)
                # Known deterministic mini-probe signs in fixture (not a
                # claim of native frame schedule or separately validated lock).
                H,P,Q=subtract_model(g,p*(-1)**f,p*(-1)**(f+1))
                y=H@x[f]+P+Q+(rng.normal(size=511)+1j*rng.normal(size=511))*np.sqrt(m.VAR/2)
                ar=[];ra=[];se=[]
                for region,phase in zip(regions,mismatches):
                    G=H[region];z=y[region]-phase*(P[region]+Q[region])
                    a,rank=infer(G,z);ar.append(a);ra.append(rank)
                    se.append(np.any(G!=0,axis=0))
                arms.append(ar);ranks.append(ra);seen.append(se)
            arms=np.array(arms).transpose(1,0,2,3)
            seen=np.array(seen).transpose(1,0,2)
            for drop in ((),(7,8)):
                aa=arms.copy();aa[:,list(drop)]=0
                words=[b.decode(decoder,v) for v in aa]
                err=[sum(v!=w for v,w in zip(word,ref)) for word in words]
                vis=seen.copy();vis[:,list(drop)]=False
                null=[]
                for mask in vis[:3]:
                    keep=np.repeat(mask.ravel(),4)
                    dim,_=r.rank([row for row,v in zip(rows,keep) if v],nb);null.append(nb-dim)
                print(json.dumps(dict(seed=seed,geometry=which,drops=drop,ranks=ranks[0],nullity=null,errors=err)),flush=True)
    print(json.dumps(dict(cpu_s=process_time()-t)))

if __name__=='__main__':main()
