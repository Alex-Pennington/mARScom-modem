# SPDX-License-Identifier: GPL-3.0-or-later
"""Offline endpoint replay after shared479.build(). Stock decode only.
Freeze zero-delay 0.25 <= quality < 0.32, alternate wins, disagreement.
Require the same nonstock winner in first and refined candidate-trained
lists and under shared-template refined scoring. Only full blocks before
stock EOM are eligible. Fail any new wrong, exact loss, increased errors
or null acceptance. Require a fresh gain on a disjoint channel to advance."""
from lock479 import Path,shutil,subprocess,sub,ThreadPoolExecutor,json,os,fixture

def build():
    root=Path('defer479')
    shutil.copytree('shared479',root)
    h=root/'m110d/appd_walsh.h'
    s=sub(h.read_text(),'if(probe_mode==1 && (block-in.start_sym)/(channels*kWalshLen)==6){',
          'if(probe_mode==1 && !delay){')
    start=s.index('                double v0=value(initial);')
    end=s.index('            auto augmented=',start)
    s=s[:start]+r'''                auto sharedBest=std::make_pair(value(initial),initial);
                for(auto w:second){
                    double val=value(w);
                    if(val>sharedBest.first)sharedBest={val,w};
                }
                auto fw=extend(base,first).second;
                auto rw=refinedBest.second;
                auto sw=sharedBest.second;
                bool change=fw==rw && rw==sw && rw!=initial;
                std::fprintf(stderr,"defer %ld %d %llu %llu %llu %llu\n",
                    (block-in.start_sym)/(channels*kWalshLen),int(change),
                    (unsigned long long)initial,(unsigned long long)fw,
                    (unsigned long long)rw,(unsigned long long)sw);
            }
'''+s[end:]
    s=sub(s,'if(use_predict && std::getenv("SHADOW479")','if(std::getenv("SHADOW479")')
    s=sub(s,'if(idx==6){','if(v!=refined && bq<0.32 && alt_wins){')
    s=sub(s,'                    if(!d && mode==2)continue;',
          '                    if(d)continue;\n                    use_predict=true;')
    s=sub(s,'                probe_mode=0;','                probe_mode=0;\n                use_predict=false;')
    h.write_text(s)
    subprocess.run(['g++','-O2','-std=c++17','-pthread','-Idefer479','-DM110D_WALSH_FING_THR=2.0',
                    'defer479/bench.cpp','-o','defer479/probe'],check=True)

def bits(w):
    return ''.join(str((w>>((i+34)%40))&1) for i in range(40))

def test(t):
    seed,fade,n,mode,snr=t
    def arm(shadow):
        env={k:v for k,v in os.environ.items() if not k.endswith('479')}
        env.update(FADE479=str(fade),NOISE479=str(n))
        if shadow:env['SHADOW479']='1'
        p=subprocess.run(['defer479/probe',str(seed),'short',str(snr),'-75','-20','.5','-6',
                          '300','2700',mode,'0'],env=env,capture_output=True,text=True,check=True,timeout=180)
        ref,data=p.stdout.splitlines()
        assert ref==fixture(seed)
        a=data.split(' ')
        return a[1:6],a[-1],[list(map(int,l.split()[1:])) for l in p.stderr.splitlines() if l.startswith('defer ')]
    a=arm(False)
    hdr,data,rows=arm(True)
    assert a[:2]==(hdr,data) and not a[2]
    ref=''.join(format(int(c,16),'04b') for c in fixture(seed))
    obs=''.join(format(int(c,16),'04b') for c in data)
    eom=int(hdr[3])
    def label(v):return 'M' if hdr[2]=='0' else 'E' if mode!='null' and hdr[1]=='1' and eom==len(ref) and v==ref else 'W'
    def errors(v):return sum(x!=y for x,y in zip(v,ref)) if mode!='null' and len(v)==len(ref) else None
    out=obs
    detail=[]
    if hdr[1:3]==['1','1'] and eom==len(obs):
        for idx,change,*words in rows:
            l=idx*40
            if l<0 or l+40>eom:continue
            assert bits(words[0])==obs[l:l+40]
            if change:out=out[:l]+bits(words[2])+out[l+40:]
            detail.append([idx,change,[sum(x!=y for x,y in zip(bits(w),ref[l:l+40])) for w in words]])
    return [t,label(obs)+label(out),errors(obs),errors(out),eom,len(rows),detail]

if __name__=='__main__':
    build()
    jobs=[(4796532,4791001,n,'single',-1) for n in (4798002,4798004)]
    jobs.extend((s,s,s,'single',-3) for s in (4798101,4798103))
    with ThreadPoolExecutor(2) as pool:
        for row in pool.map(test,jobs):print(json.dumps(row),flush=True)
