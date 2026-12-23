# SPDX-License-Identifier: GPL-3.0-or-later
"""Bounded paired screen, scratch after shared479.build(). Preserve stock
deliveries. On retry require both candidate-trained and shared-template
confirmation at every first/refined disagreement. Strictly better rival
vetoes. No substitution. Require no new wrong, no loss, no null accept,
and independent benefit. Report conditional and independent tests separately."""
from lock479 import Path,shutil,subprocess,sub,run,ThreadPoolExecutor,json,fixture

def build():
    root=Path('checkshared479')
    shutil.copytree('shared479',root)
    h=root/'m110d/appd_walsh.h'
    s=sub(h.read_text(),'if(idx==6){','if(v!=refined){')
    s=sub(s,'if(probe_mode==1 && (block-in.start_sym)/(channels*kWalshLen)==6){',
          'if(probe_mode==1 && !delay && refinedBest.second==initial){')
    start=s.index('                std::array<std::pair<double,uint64_t>,2> top')
    end=s.index('            auto augmented=',start)
    s=s[:start]+r'''                int ahead=0;
                for(auto w:second)if(w!=initial && value(w)>v0)ahead++;
                std::fprintf(stderr,"agreement %ld %d\n",(block-in.start_sym)/(channels*kWalshLen),ahead);
            }
'''+s[end:]
    h.write_text(s)
    subprocess.run(['g++','-O2','-std=c++17','-pthread','-Icheckshared479','-DM110D_WALSH_FING_THR=2.0',
                    'checkshared479/bench.cpp','-o','checkshared479/probe'],check=True)

def test(t):
    n,seed,fade,mode,snr=t
    def arm(env):return run(n,env,'checkshared479/probe',seed,fade,mode,snr)
    a=arm({})
    if a[1]!='M' or not any(l.startswith('phase ') and l.split()[2]=='17' and l.split()[1]!='17'
                            for l in a[-1]):
        return [t,a[1]*4,None]
    b=arm({'COUNT479':'1','SHADOW479':'1'})
    dis=[int(l.split()[1]) for l in b[-1] if l.startswith('word ') and int(l.split()[4])]
    assert len(set(dis))==len(dis)
    ok={int(l.split()[1]) for l in b[-1] if l.startswith('confirm ') and l.split()[2:]==['0','1']}
    votes={int(l.split()[1]):int(l.split()[2]) for l in b[-1] if l.startswith('agreement ')}
    old=set(dis)<=ok
    new=old and all(votes.get(i)==0 for i in dis)
    return [t,a[1]+b[1]+(b[1] if old else 'M')+(b[1] if new else 'M'),[dis,votes,b[4]]]

if __name__=='__main__':
    build()
    seeds=[s for s in range(4796401,4798001) if len(fixture(s))==90][:4]
    assert len({fixture(s)[60:70] for s in [4795418,4795538,*seeds]})==6
    jobs=[(n,s,4791001,'single',-1) for s in [4795418,4795538,*seeds] for n in (4795009,4795012)]
    jobs.extend((n,seeds[0],4791001,'single',-1) for n in range(4798001,4798007))
    jobs.extend((n,n,n,m,-3) for n in range(4798101,4798104) for m in ('single','dual','null'))
    with ThreadPoolExecutor(3) as pool:
        for row in pool.map(test,jobs):print(json.dumps(row),flush=True)
