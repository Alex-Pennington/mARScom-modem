# SPDX-License-Identifier: GPL-3.0-or-later
"""Synthetic paired full bursts. Route using only preamble evidence.
On unsupported paths compare per-word smooth direct fits at the original lock."""
import os
from pathlib import Path
import shutil
import subprocess
import sys
from time import process_time
import numpy as np
from capture525 import setup,change
from union524 import pre,post,decision,run,panel,fit524
from guard524 import allow
from transfer524 import close
from trend526 import read,profile,root

trial=Path("route526")
fit524.root=pre
overlay=r'''
    if(profile526){
        double high=-1;
        uint64_t winner=initial;
        bool tie=false;
        for(auto item:ranked){
            score(item.second);
            // Solve the real Gram system by successive orthogonalization.
            double m[5]={};
            cplx rhs[3]={};
            for(int k=0;k<count;k++){
                double t=(k+first/stride+0.5)/1280.-1.;
                double e=std::norm(a[k]);
                cplx r=std::conj(a[k])*received[timing_radius][k];
                for(int u=0;u<5;u++){m[u]+=e;e*=t;}
                for(int u=0;u<3;u++){rhs[u]+=r;r*=t;}
            }
            double A=m[1]/m[0],B=m[2]/m[0];
            double e1=m[2]-A*m[1],C=(m[3]-A*m[2])/e1;
            double e2=m[4]-B*m[2]-C*C*e1;
            if(!(m[0]>0 && e1>0 && e2>0))std::abort();
            cplx r1=rhs[1]-A*rhs[0],r2=rhs[2]-B*rhs[0]-C*r1;
            double v=std::norm(rhs[0])/m[0]+std::norm(r1)/e1+std::norm(r2)/e2;
            if(v>high){high=v;winner=item.second;tie=false;}
            else if(v==high && item.second!=winner)tie=true;
        }
        if(tie)winner=initial;
        std::fprintf(stderr,"profile %d %llu %.17g %d\n",
            int((block-in.start_sym)/(channels*kWalshLen)),
            (unsigned long long)winner,high,int(winner!=initial));
        std::vector<int> bits(channels);
        for(int j=0;j<channels;j++)bits[j]=(winner>>j)&1;
        return bits;
    }
'''


def build():
    trial.mkdir(mode=0o700)
    for d in ('m110d','channel'):
        shutil.copytree(post/d,trial/d)
    src='inline bool profile526;\n'+(post/'bench.cpp').read_text()
    src=change(src,"expand524=*arm=='3';","profile526=*arm=='4'; expand524=*arm=='3'||profile526;")
    (trial/'bench.cpp').write_text(src)
    h=trial/'m110d/appd_walsh.h'
    h.write_text(change(h.read_text(),'    if(best.second!=initial){',overlay+'    if(best.second!=initial){'))
    subprocess.run(['g++','-std=c++17','-O2','-static','-ffp-contract=off','-pthread',
                    f'-I{trial}','-DM110D_WALSH_FING_THR=2.0',trial/'bench.cpp','-o',trial/'probe'],check=True)


def choose(seed):
    if not (pre/f'{seed}.pre').stat().st_size:
        return 'direct',0
    if allow(seed):
        return 'wide',decision(seed)
    lag,delta=close(seed)
    if abs(lag).min()>4 and abs(lag).max()<7.75 and np.ptp(lag)<=.25 and delta.sum()>0:
        return 'close',decision(seed)
    return 'direct',0


def check(t,order,seed):
    os.environ.update(PAYLOAD524=str(seed),SHIFT524='0')
    path=pre/str(seed)
    digest,(_,label,_),_=run([*t[:-1],'1'],order,path,exe=pre/'probe')
    tic=process_time()
    route,shift=choose(seed)
    ms=round((process_time()-tic)*1e3,1)
    os.environ['SHIFT524']=str(shift)
    arm='4' if route=='direct' else '3'
    other,(_,truth,(stock,base,test)),logs=run([*t[:-1],'02'+arm],order,path,True,trial/'probe')
    assert label==truth and digest==other
    path.unlink()
    traces=[]
    for row in logs:
        if row.startswith('profile '):
            _,idx,word,score,changed=row.split()
            traces.append([int(idx),int(changed)])
            if (root/f'{seed}.{idx}.3').exists():
                z=read(seed,int(idx))
                w=np.unique(z.ranked[:,0].astype(np.int64))
                s=profile(z,w,z.y[1:2])[0]
                assert int(word)==w[s.argmax()]
                np.testing.assert_allclose(float(score),s.max(),rtol=1e-10)
    def endpoint(x):
        return x if x[2:4]==stock[2:4] else stock
    def errors(x):
        if not x[2]:
            return 'M'
        if not x[1] or x[3]!=len(truth)*4 or len(x[-1])!=len(truth) or t[8]=='null':
            return 'W'
        diff=np.unpackbits(np.frombuffer(bytes.fromhex(truth),dtype='u1')^
                           np.frombuffer(bytes.fromhex(x[-1]),dtype='u1'))
        return [int(diff[j:j+40].sum()) for j in range(0,len(diff),40)]
    print(seed,t[0],t[8],digest[:16],route,shift,ms,'stock spacing routed raw',
          *map(errors,(stock,endpoint(base),endpoint(test),test)), 'recovery',test[5],traces,flush=True)


def trials(group):
    if group=='check':
        for s in [5250108,5240504,5240502,5250109,*panel,4710175,4710365,4710420,4710436,4710427,
                  5250110,5250111]:
            yield *setup(s),s
    elif group=='fresh':
        for j in range(6):
            yield *setup([4701030,4700985,4710365][j%3]),5260101+j
        for j,mode in enumerate(['single','single','dual','dual','null','null']):
            s=5260201+j
            sign=1 if j%2==0 else -1
            yield [s,-3,75*sign,20*sign,1,0,450,2550,mode,'10'],1,s
    else:
        raise ValueError(group)


if __name__=='__main__':
    if not (trial/'probe').exists():
        build()
    for t in trials(sys.argv[1]):
        check(*t)
