# SPDX-License-Identifier: GPL-3.0-or-later
"""Explain the 4790011 discordance only. No more tuning or new screen."""
from four479 import Path,shutil,subprocess,sub,fixture,score,ThreadPoolExecutor

def build():
    root=Path('why479')
    shutil.copytree('four479',root)
    h=root/'m110d/appd_walsh.h'
    s=sub(h.read_text(),'                std::fprintf(stderr,"check ',r'''                if(idx==6){
                    int near=40,above=0;
                    double truth=predict(ref,4);
                    for(auto item:ranked){
                        near=std::min(near,__builtin_popcountll(item.second^ref));
                        above+=predict(item.second,4)>truth;
                    }
                    std::fprintf(stderr,"explain %d %d %.9f %.9f %.9f\n",near,above,truth,predict(initial,4),best.first);
                }
                std::fprintf(stderr,"check ''')
    h.write_text(s)
    subprocess.run(['g++','-O2','-std=c++17','-pthread','-Iwhy479','-DM110D_WALSH_FING_THR=2.0',
                    'why479/bench.cpp','-o','why479/probe'],check=True)

def run(conf):
    mode,snr=conf
    t=[4790011,snr,-75,-20,.5,-6,300,2700,mode,'10']
    p=subprocess.run(['why479/probe',str(t[0]),'short',*map(str,t[1:])],
                     capture_output=True,text=True,check=True,timeout=240)
    ref,candidate,stock=p.stdout.splitlines()
    assert ref==fixture(t[0]) and candidate.startswith('1 ') and stock.startswith('0 ')
    arms=[]
    for line in [stock,candidate]:
        *meta,data=line.split(' ')
        arms.append([*map(int,meta[1:]),data])
    assert score([t,ref,arms])=='WWW' and all(a[3]==360 for a in arms)
    old,new=[a[-1] for a in arms]
    assert old[:60]==new[:60] and old[70:]==new[70:]
    x,y=[int(w[60:70],16)^int(ref[60:70],16) for w in (old,new)]
    audit,=[l for l in p.stderr.splitlines() if l.startswith('explain ')]
    return conf,audit,(x&~y).bit_count(),(y&~x).bit_count(),y

if __name__=='__main__':
    build()
    with ThreadPoolExecutor(3) as pool:
        rows=list(pool.map(run,[('single',-3),('single',-1),('dual',-3)]))
    for conf,audit,fixed,added,y in rows:
        print(conf,audit,'fixed',fixed,'introduced',added,'distance to -3 single',(y^rows[0][-1]).bit_count())
