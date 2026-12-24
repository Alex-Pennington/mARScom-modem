# SPDX-License-Identifier: GPL-3.0-or-later
"""Fixed-list synthetic diagnostics only. Run in private scratch after capture525."""
from pathlib import Path
from copy import copy
import os
import shutil
import subprocess
import numpy as np
from capture525 import setup,root,change,run
from audit525 import read,matrix,digits
from project525 import independent_gain,predict

work=Path("clean526")
cases=[(5250108,1),(5240504,1),(5240502,1),(5250109,1),(4700985,6),(4710365,0)]
draws=4


def build():
    work.mkdir(mode=0o700)
    for name in ("channel","m110d"):
        shutil.copytree(root/name,work/name)
    h=work/"channel/appe_channel.h"
    key="        double sd = std::sqrt(v);"
    h.write_text(change(h.read_text(),key,"        signal526=y;\n"+key))
    h=work/"m110d/appd_rx.h"
    line=next(x for x in h.read_text().splitlines() if 'cplx v = f > 0' in x)
    h.write_text(change(h.read_text(),line,
        "        const auto& samples526=select526<0 ? y_ : bb526.at(select526);\n"+
        line.replace('y_','samples526')))
    src=r'''
#include <complex>
#include <vector>
inline std::vector<double> signal526;
inline std::vector<std::vector<std::complex<double>>> bb526;
inline int select526=-1;
'''+(root/"bench.cpp").read_text()
    src=change(src,'    if(mode=="null"){',r'''
    auto save526=[&](std::vector<double> v){
        if(v.size()!=audio.size())std::abort();
        appe::run_biquads(appe::audio_filter(cfg,kSampleRate),v);
        bb526.push_back(to_baseband(v,kSampleRate,kSampleRate/(int)kSymbolRate));
    };
    save526(signal526);
    int start526=std::stoi(std::getenv("START526"));
    for(int j=0;j<=std::stoi(std::getenv("DRAWS526"));j++){
        appe::Rng gen(j==0?seed:start526+j-1,1);
        std::vector<double> v(audio.size());
        for(auto& x:v)x=std::sqrt(stats.noise_var)*gen.normal();
        save526(v);
    }
    if(mode=="null"){''')
    (work/"bench.cpp").write_text(src)
    h=work/"m110d/appd_walsh.h"
    key="            for(auto& v:received)vec(v);"
    h.write_text(change(h.read_text(),key,key+r'''
            if(index==std::stoi(std::getenv("INDEX526"))){
                auto fp=std::fopen((prefix+".waves").c_str(),"wbx");
                if(!fp)std::abort();
                for(select526=0; select526<(int)bb526.size();select526++)
                    for(int j=0;j<alignments;j++)for(int k=0;k<count;k++){
                        auto z=in.sample(block+(first+stride*k)/(in.sps*in.clock_ratio),
                                         timing+j-timing_radius);
                        double pair[]={z.real(),z.imag()};
                        if(std::fwrite(pair,sizeof(double),2,fp)!=2)std::abort();
                    }
                select526=-1;
                if(std::fclose(fp))std::abort();
            }
'''))
    subprocess.run(['g++','-std=c++17','-O2','-static','-ffp-contract=off','-pthread',
                    f'-I{work}','-DM110D_WALSH_FING_THR=2.0',work/'bench.cpp','-o',work/'probe'],check=True)


def capture(seed,index):
    t,order=setup(seed)
    path=work/str(seed)
    first=5260001+draws*cases.index((seed,index))
    os.environ.update(PAYLOAD524=str(seed),OUT525=str(path),SHIFT524='0',INDEX526=str(index),
                      START526=str(first),DRAWS526=str(draws))
    digest,_,_=run([*t[:-1],'3'],order,path,exe=work/'probe')
    path.unlink()
    print(seed,t[:-1],first,digest[:16],flush=True)


def inputs(seed,index):
    name=f'{seed}.{index}.3'
    assert (root/name).read_bytes()==(work/name).read_bytes()
    z=read(seed,index)
    waves=np.fromfile((work/name).with_suffix('.waves'),complex).reshape(draws+2,*z.y.shape)
    residual=np.max(abs(z.y-waves[0]-waves[1]))
    assert residual<1e-10,residual
    words=np.unique(z.ranked[:,0].astype(np.int64))
    assert np.count_nonzero(words==z.truth)==1
    return z,words,np.vstack([waves[:1,1],z.y[1:2],waves[0,1]+waves[2:,1]]),residual


def gainfit(z,y):
    q=copy(z)
    q.y=z.y.copy()
    q.y[1]=y
    return independent_gain(q)[0]


def templates(z,words):
    encoded=digits((words[:,None]>>np.arange(40))&1)
    x=np.zeros((len(words),z.y.shape[1]),complex)
    for j in range(40):
        x+=z.bank[j,encoded[:,j],0]
    return x


def scores(z,words,train,test):
    # Keep the dictionary fixed. First index trains gains, second evaluates.
    ix=(np.arange(test.shape[1])+z.start)//64
    gains=train[:,ix]
    cross=(gains[:,None,:].conj()*test[None,:,:]).reshape(-1,len(ix))
    parts=[]
    for i in range(0,len(words),128):
        x=templates(z,words[i:i+128])
        rhs=(2*(cross@x.conj().T).real).reshape(len(gains),len(test),len(x))
        parts.append(rhs-((abs(gains)**2)@(abs(x)**2).T)[:,None,:])
    return np.concatenate(parts,axis=2)


def ranks(z,words,s):
    true=np.flatnonzero(words==z.truth).item()
    rank=1+(s>s[...,true,None]).sum(-1)
    err=np.array([(int(w)^z.truth).bit_count() for w in words])[s.argmax(-1)]
    return rank,err


def check(seed,index):
    z,w,y,residual=inputs(seed,index)
    g=np.stack([gainfit(z,row) for row in y])
    s=scores(z,w,g,y)
    e=np.vdot(y[1],y[1]).real
    old=np.concatenate([predict(z,w[i:i+128],g[1]) for i in range(0,len(w),128)])
    np.testing.assert_allclose(s[1,1]/e,old,atol=1e-10,rtol=0)
    r,err=ranks(z,w,s)
    true=np.flatnonzero(w==z.truth).item()
    winner=s[1,1].argmax()
    for k in [true,winner]:
        x=matrix(z,w[k])[:,0]*g[:,(np.arange(y.shape[1])+z.start)//64]
        direct=(abs(y)**2).sum(1)-(abs(x[:,None,:]-y)**2).sum(2)
        np.testing.assert_allclose(s[:,:,k],direct,atol=1e-9,rtol=1e-10)
    delta=(s[:,:,true]-s[:,:,winner])/e
    print(seed,len(w),'residual',f'{residual:.3g}','ranks',r[:2,:2].flatten().tolist(),
          'errors',err[:2,:2].flatten().tolist(),'margin x1000',np.round(1000*delta[:2,:2].flatten(),3),
          'new CCN,NCC,shared,split rank',r[0,2:],r[2:,0],r.diagonal()[2:],r[[2,4],[3,5]],flush=True)


if __name__=='__main__':
    if not work.exists():
        build()
    for seed,index in cases:
        if not (work/f'{seed}.{index}.waves').exists():
            capture(seed,index)
        check(seed,index)
