# SPDX-License-Identifier: GPL-3.0-or-later
"""Fixed receiver-only exception in a scratch copy. Preserve EOM fallback.
Screen exposed controls first. The fresh set is small and descriptive."""
from lag523 import work
from order523 import root, run, change, target, score
from predictive_panel import jobs
from pathlib import Path
from tempfile import TemporaryDirectory
import shutil
import subprocess
import sys

trial=Path('agree523')
rule=r'''
            if(cv<=0 && retry_lag){
                // Require all four maxima (two words x two metrics) at the
                // same adjacent delay and at unchanged common timing.
                int selected=-1;
                bool agree=true;
                double chosen[2]={};
                for(int w=0;w<2;w++){
                    uint64_t word=w?best.second:initial;
                    double high[2]={-1e100,-1e100};
                    int id[2]={-1,-1};
                    for(int lag=delay-1;lag<=delay+1;lag++){
                        fill(lag);
                        score(word);
                        for(int j=0;j<3;j++){
                            double values[2]={explained[j]/energy[j],predict(word,j-1)};
                            for(int k=0;k<2;k++){
                                if(!std::isfinite(values[k]))agree=false;
                                if(values[k]>high[k]){
                                    high[k]=values[k];
                                    id[k]=3*(lag-delay+1)+j;
                                }else if(values[k]==high[k])id[k]=-1;
                            }
                        }
                    }
                    if(w==0)selected=id[0];
                    agree=agree && id[0]==selected && id[1]==selected;
                    chosen[w]=high[1];
                }
                fill(delay);
                if(agree && (selected==1 || selected==7) && chosen[1]>chosen[0]){
                    std::fprintf(stderr,"pass %ld %d %.12g\n",
                       (block-in.start_sym)/(channels*kWalshLen),selected,chosen[1]-chosen[0]);
                    cv=chosen[1]-chosen[0];
                }
            }
'''


def build():
    trial.mkdir(mode=0o700)
    for d in ('m110d','channel'):
        shutil.copytree(work/d,trial/d)
    h=trial/'m110d/appd_walsh.h'
    s=h.read_text()
    a=s.index('            for(int lag=delay-1;')
    b=s.index('            if(cv<=0)',a)
    h.write_text(s[:a]+rule+s[b:])
    s=(root/'bench.cpp').read_text()
    s=change(s,'inline int draw_order;', 'inline int draw_order;\ninline bool retry_lag;')
    s=change(s,"use_predict=*arm=='1';","use_predict=*arm!='0'; retry_lag=*arm=='2';")
    (trial/'bench.cpp').write_text(s)
    subprocess.run(['g++','-std=c++17','-O2','-static','-ffp-contract=off',
                    '-pthread',f'-I{trial}','-DM110D_WALSH_FING_THR=2.0',
                    trial/'bench.cpp','-o',trial/'probe'],check=True)


def check(t,order):
    t=[*t[:-1],t[-1]+'2']
    with TemporaryDirectory(dir=trial) as folder:
        digest,(_,truth,arms),events=run(t,order,Path(folder)/'audio',exe=trial/'probe')
    stock,p,q=arms
    def endpoint(x):
        return x if stock[2:4]==x[2:4] else stock
    def errors(x):
        if not x[2] or len(x[-1])!=len(truth):
            return None
        return (int(x[-1],16)^int(truth,16)).bit_count()
    passes=[x for x in events if x.startswith('pass ')]
    if not passes:
        assert p==q
    print(t[0],t[8],order,digest[:16],score([t,truth,[stock,p]]),
          score([t,truth,[stock,q]])[-1],list(map(errors,[stock,endpoint(p),endpoint(q)])),
          'edits/veto',p[6:8],passes,flush=True)


def screen():
    check(target,1)
    old={t[0]:t for t in jobs()}
    for seed in [4700083,4700096,4700182,4700202,4700784,4700985,4701004,4701030]:
        check(old[seed],0)


def fresh():
    for i in range(12):
        k=1 if i%2==0 else -1
        mode=['dual','single','null'][i//4]
        check([5230101+i,-3,75*k,20*k,2,0,450,2550,mode,'10' if i%4<2 else '01'],1)


if __name__=='__main__':
    if not trial.exists():
        build()
    {'screen':screen,'fresh':fresh}[sys.argv[1]]()
