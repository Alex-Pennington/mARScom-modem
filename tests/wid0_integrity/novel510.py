# SPDX-License-Identifier: GPL-3.0-or-later
"""Paired endpoint replay after slope510.build(). Only change a full block
if both unique winners agree and that word was absent from the original
union. Preserve stock EOM and all existing eligibility gates. Fail any
new wrong, exact loss, error increase or noise acceptance. Require a fresh
independent exact gain. All small groups are diagnostic."""
from defer479 import Path,shutil,subprocess,sub,ThreadPoolExecutor,json,os,fixture,bits
from fadecheck479 import src

vote=r'''
                auto winner=[](const auto& words){
                    Pair top{-1e20,0};
                    int ties=0;
                    for(auto item:words){
                        if(item.second>top.first){top={item.second,item.first};ties=1;}
                        else if(item.second==top.first)ties++;
                    }
                    return std::make_pair(top.second,ties==1);
                };
                auto x0=winner(cache);
                bool novel=x0.second && !merged.count(x0.first);
                W alt=initial;
                bool change=false;
                if(novel){
                    for(auto item:cache)smooth[item.first]=linear(item.first);
                    auto x1=winner(smooth);
                    alt=x1.first;change=x1.second && x0.first==alt;
                }
                std::fprintf(stderr,"vote %d %d %d %llu %llu %llu\n",id,novel,change,
                     (unsigned long long)initial,(unsigned long long)x0.first,(unsigned long long)alt);
'''

def build():
    root=Path('novel510')
    shutil.copytree('defer479',root)
    s=Path('slope510/m110d/appd_walsh.h').read_text()
    i=s.index('                for(auto item:cache)smooth')
    j=s.index('            auto augmented=',i)
    s=s[:i]+vote+'            }\n'+s[j:]
    s=sub(s,'if(idx==6 || (idx==0 && std::getenv("ZERO510"))){','if(v!=refined && bq<0.32 && alt_wins){')
    (root/'m110d/appd_walsh.h').write_text(s)
    subprocess.run(['g++','-O2','-std=c++17','-pthread','-Inovel510','-DM110D_WALSH_FING_THR=2.0',
                    'novel510/bench.cpp','-o','novel510/probe'],check=True)

def test(t):
    seed,fade,n,mode,snr=t
    def arm(shadow):
        env={k:v for k,v in os.environ.items() if not k.endswith(('479','510'))}
        env.update(FADE479=str(fade),NOISE479=str(n))
        if shadow:env['SHADOW479']='1'
        p=subprocess.run(['novel510/probe',str(seed),'short',str(snr),'-75','-20','.5','-6',
                          '300','2700',mode,'0'],env=env,capture_output=True,text=True,check=True,timeout=240)
        ref,data=p.stdout.splitlines()
        assert ref==fixture(seed)
        a=data.split(' ')
        return a[1:6],a[-1],[list(map(int,l.split()[1:])) for l in p.stderr.splitlines() if l.startswith('vote ')],int(a[9])
    a=arm(False)
    hdr,data,rows,cpu=arm(True)
    assert a[:2]==(hdr,data) and not a[2]
    ref=''.join(format(int(c,16),'04b') for c in fixture(seed))
    obs=''.join(format(int(c,16),'04b') for c in data)
    eom=int(hdr[3])
    def label(v):return 'M' if hdr[2]=='0' else 'E' if mode!='null' and hdr[1]=='1' and eom==len(ref) and v==ref else 'W'
    def errors(v):return sum(x!=y for x,y in zip(v,ref)) if mode!='null' and len(v)==len(ref) else None
    out=obs
    detail=[]
    if hdr[1:3]==['1','1'] and eom==len(obs):
        for idx,novel,change,*words in rows:
            l=idx*40
            if l<0 or l+40>eom:continue
            assert bits(words[0])==obs[l:l+40]
            if change:out=out[:l]+bits(words[1])+out[l+40:]
            detail.append([idx,novel,change,[sum(x!=y for x,y in zip(bits(w),ref[l:l+40])) for w in words[:2+novel]]])
    return [t,label(obs)+label(out),errors(obs),errors(out),eom,len(rows),detail,a[3],cpu]

def matched():
    # Rank by nominal block 0 and 6 simulated magnitudes alone.
    s=src.replace('4791001','5100111').replace('5100001','5103001').replace('5100128','5103128')
    s=s.replace('i<40','i<80').replace('6*5120+128*i','(i/40)*6*5120+128*(i%40)').replace('e/40','e/80')
    Path('profile510.cpp').write_text(s)
    subprocess.run(['g++','-O2','-std=c++17','-Inovel510','profile510.cpp','-o','profile510'],check=True)
    fades=[int(l.split()[0]) for l in subprocess.check_output(['./profile510'],text=True).splitlines()]
    seeds=[s for s in range(5104001,5105001) if len(fixture(s))==90][:4]
    assert len(seeds)==len(fades)==4
    return [(s,fades[i],5105001+i,'single',snr) for i,s in enumerate(seeds) for snr in (-1,8)]

if __name__=='__main__':
    build()
    jobs=[(5101136,5100111,5102002,'single',-1),(4790011,4790011,4790011,'single',-1),
          (4793197,4790011,4790011,'single',-1)]
    jobs+=matched()+[(s,s,s,m,-3) for s in (5105101,5105102) for m in ('dual','null')]
    with ThreadPoolExecutor(3) as pool:
        for row in pool.map(test,jobs):print(json.dumps(row),flush=True)
