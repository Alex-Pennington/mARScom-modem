# SPDX-License-Identifier: GPL-3.0-or-later
"""Paired challenge of profile leadership within the refined trellis.
For direct routes, any disagreement returns the entire stock output."""
from route526 import trial,pre,choose,Path,shutil,subprocess,os,setup,change
from order523 import run

dest=Path('agree526')


def build():
    dest.mkdir(mode=0o700)
    for d in ('m110d','channel'):
        shutil.copytree(trial/d,dest/d)
    shutil.copyfile(trial/'bench.cpp',dest/'bench.cpp')
    h=dest/'channel/appe_channel.h'
    h.write_text(change(h.read_text(),'Rng rng(c.seed, 1);',
        'Rng rng(std::stoull(std::getenv("NOISE526")), 1);'))
    h=dest/'m110d/appd_walsh.h'
    h.write_text(change(h.read_text(),'        if(tie)winner=initial;',r'''
        int i526=0;
        bool leader526=false;
        walsh_visit_paths(ref1,ref2,code,[&](const auto& bits){
            if(i526++%24==0 && pack(bits)==winner)leader526=true;
        });
        if(i526!=64*24)std::abort();
        std::fprintf(stderr,"agree %d\n",int(!tie && leader526));
        if(tie)winner=initial;'''))
    subprocess.run(['g++','-std=c++17','-O2','-static','-ffp-contract=off','-pthread',
                    f'-I{dest}','-DM110D_WALSH_FING_THR=2.0',dest/'bench.cpp','-o',dest/'probe'],check=True)


def check(t,order,seed,noise):
    path=pre/str(seed)
    os.environ.update(PAYLOAD524=str(seed),NOISE526=str(noise),SHIFT524='0')
    exe=dest/'probe'
    # Write stock audio once. The preamble probe reads exactly that audio.
    digest,(_,label,[stock]),_=run([*t[:-1],'0'],order,path,exe=exe)
    d,(_,ref,_),_=run([*t[:-1],'1'],order,path,True,pre/'probe')
    route,shift=choose(seed)
    os.environ['SHIFT524']=str(shift)
    arm='4' if route=='direct' else '3'
    h,(_,truth,[test]),logs=run([*t[:-1],arm],order,path,True,exe)
    assert digest==d==h and truth==label==ref
    path.unlink()
    votes=[int(x.split()[1]) for x in logs if x.startswith('agree ')]
    if arm=='4':
        assert test[5]==len(votes)
    endpoint=test if test[2:4]==stock[2:4] else stock
    result=endpoint if all(votes) else stock
    def errors(x):
        if not x[2]:
            return 'M'
        if not x[1] or x[3]!=len(truth)*4 or len(x[-1])!=len(truth) or t[8]=='null':
            return 'W'
        return [(int(x[-1][j:j+10],16)^int(truth[j:j+10],16)).bit_count()
                for j in range(0,len(truth),10)]
    print(seed,t[0],noise,t[8],digest[:16],route,'calls',test[5],votes,'stock routed agreed',
          errors(stock),errors(endpoint),errors(result),flush=True)


if __name__=='__main__':
    if not (dest/'probe').exists():
        build()
    for seed in [5260101,5260102]:
        t,order=setup(4701030 if seed%2 else 4700985)
        check(t,order,seed,t[0])
    for j in range(4):
        check(*setup(4701030 if j%2==0 else 4700985),5260301+j,5260401+j)
    for j,mode in enumerate(['single','single','dual','null']):
        s=5260501+j
        sign=1 if j%2==0 else -1
        check([s,-3,75*sign,20*sign,1,0,450,2550,mode,'10'],1,s,s)
