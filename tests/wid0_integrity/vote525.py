# SPDX-License-Identifier: GPL-3.0-or-later
"""Paired scratch-only test with stock endpoint confirmation. Support for
two paths keeps union524. Otherwise test agreement at multiple holdout widths."""
import os
from pathlib import Path
import shutil
import subprocess
import sys
from time import process_time
from hashlib import sha256
from union524 import pre,post,change,jobs,fit524,decision
from guard524 import allow
from capture525 import focus,known,setup

trial=Path('vote525')
vote=r'''
    if(vote525 && best.second!=initial){
        // Preserve the existing proposal and shortlist. Score a separate
        // union before the veto. Receiver observations alone enter here.
        std::set<uint64_t> words;
        for(const auto& item:ranked)words.insert(item.second);
        walsh_visit_paths(ref1,ref2,code,[&](const auto& bits){words.insert(pack(bits));});
        const auto& y=received[timing_radius];
        std::vector<double> power(count+1);
        std::vector<cplx> cross(count+1);
        using Halves=std::array<double,2>;
        const int widths[4]={1,2,4,10};
        double high[4]={-1e100,-1e100,-1e100,-1e100};
        uint64_t winner[4]{};
        bool tied[4]{};
        Halves half_best[4]{},half_initial[4]{};
        for(auto word:words){
            score(word);
            for(int k=0;k<count;k++){
                power[k+1]=power[k]+std::norm(a[k]);
                cross[k+1]=cross[k]+std::conj(a[k])*y[k];
            }
            auto section=[&](const auto& v,int l,int h){
                return v[std::clamp(h,0,count)]-v[std::clamp(l,0,count)];
            };
            int width=kWalshLen*in.sps/stride;
            for(int w=0;w<4;w++){
                Halves saved{};
                for(int j=0;j<channels;j+=widths[w]){
                    int lo=j*width-first/stride,hi=lo+widths[w]*width;
                    auto train=[&](const auto& v){
                        return section(v,lo-2*width,lo-guard/stride)+
                               section(v,hi+guard/stride,hi+2*width);
                    };
                    double norm=train(power);
                    if(!(norm>1e-12))std::abort();
                    auto gain=train(cross)/norm;
                    saved[j/(channels/2)]+=2*std::real(std::conj(gain)*section(cross,lo,hi))
                        -std::norm(gain)*section(power,lo,hi);
                }
                if(word==initial)half_initial[w]=saved;
                double total=saved[0]+saved[1];
                if(total>high[w]){
                    high[w]=total;winner[w]=word;half_best[w]=saved;tied[w]=false;
                }else if(total==high[w])tied[w]=true;
            }
        }
        std::map<uint64_t,int> votes;
        for(int w=0;w<4;w++){
            bool both=half_best[w][0]>half_initial[w][0] && half_best[w][1]>half_initial[w][1];
            if(!tied[w] && (winner[w]==initial || both))++votes[winner[w]];
        }
        int qualified=0;
        uint64_t choice=initial;
        for(auto item:votes)if(item.second>=2){qualified++;choice=item.first;}
        std::fprintf(stderr,"screen %ld %d %d %d %d %d %d\n",block,qualified,
            int(choice!=initial),int(winner[0]==choice),int(winner[1]==choice),
            int(winner[2]==choice),int(winner[3]==choice));
        if(qualified==1){
            changes++;
            if(choice==initial)blocked++;
            std::vector<int> selected(channels);
            for(int j=0;j<channels;j++)selected[j]=(choice>>j)&1;
            return selected;
        }
    }
'''


def build():
    trial.mkdir(mode=0o700)
    for d in ('m110d','channel'):
        shutil.copytree(post/d,trial/d)
    src='#include <map>\ninline bool vote525;\n'+(post/'bench.cpp').read_text()
    src=change(src,"expand524=*arm=='3';","expand524=*arm=='3'; vote525=*arm=='4';")
    (trial/'bench.cpp').write_text(src)
    h=trial/'m110d/appd_walsh.h'
    s=change(h.read_text(),'if(expand524){ref1=s1;ref2=s2;}',
             'if(expand524 || vote525){ref1=s1;ref2=s2;}')
    h.write_text(change(s,'    if(best.second!=initial){',vote+'    if(best.second!=initial){'))
    subprocess.run(['g++','-std=c++17','-O2','-static','-ffp-contract=off','-pthread',
                    f'-I{trial}','-DM110D_WALSH_FING_THR=2.0',trial/'bench.cpp','-o',trial/'probe'],check=True)


def check(t,order,seed):
    os.environ['PAYLOAD524']=str(seed)
    fit524.root=pre
    path=pre/str(seed)
    rec=path.with_suffix('.pre')
    def execute(exe,arms,mode):
        args=[exe,t[0],'short',*t[1:-1],arms,order,mode,path]
        result=subprocess.run(list(map(str,args)),text=True,capture_output=True,check=True,timeout=180)
        truth,*rows=result.stdout.splitlines()
        assert ''.join(row[0] for row in rows)==arms
        return truth,[line.split(' ') for line in rows],result.stderr.splitlines()
    # On archived trials use cached preambles from the identical setup.
    cached=rec.exists()
    if not cached:
        label,_,_=execute(pre/'probe','1','write')
    begin=process_time()
    supported=allow(seed)
    delta=decision(seed) if supported else 0.
    analysis=process_time()-begin
    os.environ['SHIFT524']=str(delta)
    arm='3' if supported else '4'
    truth,rows,logs=execute(trial/'probe','02'+arm,'write' if cached else 'read')
    if not cached:
        assert label==truth
    digest=sha256(path.read_bytes()).hexdigest()[:16]
    path.unlink()
    stock,spacing,test=rows
    def endpoint(x):
        return x if x[3:5]==stock[3:5] else stock
    def errors(x):
        if x[3]=='0':
            return 'M'
        if x[2]!='1' or int(x[4])!=4*len(truth) or len(x[-1])!=len(truth) or t[8]=='null':
            return 'W'
        return (int(x[-1],16)^int(truth,16)).bit_count()
    summary=[errors(x) for x in [stock,endpoint(spacing),endpoint(test),test]]
    print(seed,t[0],t[8],digest,arm,delta,'errors',summary,
          'CPU ms',[round(int(x[9])/1e6,2) for x in rows],round(analysis*1000,2),
          'RSS KiB',test[13],[line for line in logs if line.startswith('screen ')],flush=True)


def fresh():
    for i in range(6):
        yield known[4701030 if i%2==0 else 4700985],0,5250101+i
    for j,mode in enumerate(['single','single','dual','dual','null','null']):
        seed=5250201+j
        sign=1 if j%2==0 else -1
        yield [seed,-3,75*sign,20*sign,1,0,450,2550,mode,'10'],1,seed


if __name__=='__main__':
    if not (trial/'probe').exists():
        build()
    if sys.argv[1]=='fresh':
        for args in fresh():
            check(*args)
    elif sys.argv[1]=='check':
        for seed in [*focus,4700985,4701004,4710365,4700083]:
            check(*setup(seed),seed)
    else:
        raise ValueError('check or fresh')
