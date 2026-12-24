# SPDX-License-Identifier: GPL-3.0-or-later
"""Pair stock, original P and preamble-only spacing selection on identical audio.
Apply the same endpoint fallback. Private synthetic inputs only."""
import sys
import shutil
import subprocess
from pathlib import Path
import os
from capture524 import root, target, run, jobs, change
from fit524 import read, basis, profile, edits
from lag523 import work
from order523 import score

trial=Path('pair524')


def build():
    trial.mkdir(mode=0o700)
    for d in ('m110d','channel'):
        shutil.copytree(work/d,trial/d)
    h=trial/'m110d/appd_walsh.h'
    s=h.read_text()
    start=s.index('            std::fprintf(stderr,"edit ')
    end=s.index('            if(cv<=0)',start)
    s=s[:start]+r'''
            std::fprintf(stderr,"decision %ld %.14g\n",block,cv);
'''+s[end:]
    s=change(s,'score(word); // fill direct and delayed templates',r'''
        score(word);
        if(adjustment){
            auto original_b=b;
            fill(delay+(adjustment>0?1:-1));
            score(word);
            for(int k=0;k<count;k++)
                b[k]=original_b[k]+std::abs(adjustment)*(b[k]-original_b[k]);
            fill(delay);
        }''')
    h.write_text(s)
    bench=change(Path('order523/bench.cpp').read_text(),'inline int draw_order;',
                 'inline int draw_order; inline double adjustment;')
    bench=change(bench,"use_predict=*arm=='1';",r'''
        use_predict=*arm=='2';
        adjustment=use_predict?std::stod(std::getenv("SHIFT524")):0;
''')
    (trial/'bench.cpp').write_text(bench)
    subprocess.run(['g++','-std=c++17','-O2','-static','-ffp-contract=off',
                    '-pthread',f'-I{trial}','-DM110D_WALSH_FING_THR=2.0',
                    trial/'bench.cpp','-o',trial/'probe'],check=True)


def decision(seed):
    # If any held-out quarter favors the one-path fit, keep the old spacing.
    d,_,chips,y=read(seed)
    k,one,two=basis(chips,d)
    base=profile(y[:,k],one)[0][:,0].sum(1)
    errors=profile(y[:,k],two)[0].sum(2)
    j=errors.sum(0).argmin()
    return (j-4)/4 if (errors[:,j]<base).all() else 0.


def paired(t,order):
    seed=t[0]
    path=root/str(seed)
    digest,(_,truth,[p]),events=run([*t[:-1],'1'],order,path,exe=root/'probe')
    path.with_suffix('.events').write_text('\n'.join(events)+'\n')
    shift=decision(seed) if path.with_suffix('.pre').stat().st_size else 0.
    os.environ['SHIFT524']=str(shift)
    hash2,(_,truth2,[a,q]),audit=run([*t[:-1],'02'],order,path,True,exe=trial/'probe')
    assert digest==hash2 and truth==truth2 and q[6]==p[6]
    path.unlink()
    checks=[x.split() for x in audit if x.startswith('decision ')]
    assert len(checks)==p[6]
    changed=0
    if checks:
        for ((sym,gap,_),(_,pos,cv)) in zip(edits(seed,read(seed)[0]),checks,strict=True):
            assert sym==pos and abs(float(cv)-gap(shift))<1e-10
            changed+=int((gap(0)>0)!=(float(cv)>0))
    if not changed:
        assert p==q
    def errors(x):
        if not x[2] or len(x[-1])!=len(truth):
            return None
        return (int(x[-1],16)^int(truth,16)).bit_count()
    print(seed,t[8],digest[:16],shift,'changes',p[6],changed,score([t,truth,[a,p]]),
          score([t,truth,[a,q]]),[errors(x) for x in [a,p,q]],flush=True)


def fresh():
    for i in range(12):
        sign=1 if i%2==0 else -1
        mode='dual' if i<6 else 'single' if i<9 else 'null'
        yield [5240101+i,-3,75*sign,20*sign,[2,2,1,1,.5,.5][i%6],0,450,2550,mode,'10']


if __name__=='__main__':
    if not trial.exists():
        build()
    if sys.argv[1]=='check':
        old={t[0]:t for t in jobs()}
        for t in [target,old[4700096],old[4701004],old[4700083]]:
            paired(t,int(t[0]==target[0]))
    elif sys.argv[1]=='fresh':
        for t in fresh():
            paired(t,1)
    else:
        raise ValueError('check or fresh')
