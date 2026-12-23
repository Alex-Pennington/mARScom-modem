# SPDX-License-Identifier: GPL-3.0-or-later
"""Run after defer479.build() and map479.build() in private scratch.
Offline direct-only shadow. Fixed lists and sample grid. No label access
until lists are frozen. Check unmodified output and native score equality."""
from lock479 import Path,shutil,subprocess,sub,ThreadPoolExecutor,json,os,fixture

audit=r'''
                using W=uint64_t;
                using Pair=std::pair<double,W>;
                int id=(block-in.start_sym)/(channels*kWalshLen);
                auto startRank=stamp();
                std::vector<Pair> left,right;
                std::map<W,double> ss;
                for(W w:second){
                    if(ss.count(w))continue;
                    ss[w]=value(w);
                    left.emplace_back(cv(w),w);right.emplace_back(ss[w],w);
                }
                if(left.size()<8)std::abort();
                std::sort(left.rbegin(),left.rend());
                std::sort(right.rbegin(),right.rend());
                auto startMix=stamp();
                std::map<W,int> gen;
                int skipped=0;
                for(int i=0;i<8;i++)for(int j=0;j<8;j++){
                    W p=left[i].second,d=p^right[j].second;
                    if(__builtin_popcountll(d)>8){skipped++;continue;}
                    for(W m=d;;m=(m-1)&d){
                        gen[p^m]++;
                        if(!m)break;
                    }
                }
                for(auto it:gen)cv(it.first);
                auto endMix=stamp();
                auto expanded=cache;
                // Alternative: two flips around each of the two leading
                // refined proposals, evaluated separately from recombination.
                auto startLocal=stamp();
                auto local=merged;
                for(W p:{left[0].second,right[0].second}){
                    for(int i=0;i<40;i++){
                        W u=p^(1ULL<<i);local[u]=cv(u);
                        for(int j=0;j<i;j++){
                            W v=u^(1ULL<<j);local[v]=cv(v);
                        }
                    }
                }
                auto endLocal=stamp();
                if(size_t(40*(id+1))>audit_bits.size())std::abort();
                W ref=0;
                for(int k=0;k<40;k++)ref|=W(audit_bits.at(id*40+(k+6)%40))<<k;
                auto err=[&](W w){return __builtin_popcountll(w^ref);};
                double truth0=predict(ref,4);
                std::fprintf(stderr,"cost %d %d %zu %lld %lld %lld %lld %d %d\n",id,skipped,
                    gen.size(),baseEnd-baseStart,startMix-startRank,endMix-startMix,endLocal-startLocal,
                    err(left.front().second),err(right.front().second));
                auto report=[&](int kind,const auto& words){
                    int closest=40,ahead=0;
                    Pair win{-1e20,0};
                    for(auto item:words){
                        closest=std::min(closest,err(item.first));ahead+=item.second>truth0;
                        win=std::max(win,Pair(item.second,item.first));
                    }
                    std::fprintf(stderr,"list %d %d %zu %d %d %d %.12g\n",
                        id,kind,words.size(),closest,ahead,err(win.second),win.first-truth0);
                };
                report(0,merged);report(1,expanded);report(2,local);
                if(std::getenv("ISOLATE510")){
                    auto& grid=received[timing_radius];
                    auto orig=grid,clean=grid;
                    for(int k=0;k<count;k++){
                        auto sample=[&](){return in.sample(block+(skip+k)*stride/(in.sps*in.clock_ratio),timing);};
                        if(std::abs(sample()-orig[k])>1e-12)std::abort();
                        use_clean=true;clean[k]=sample();use_clean=false;
                    }
                    for(int j=0;j<4;j++){
                        grid=j&1?clean:orig;
                        evalgrid=j&2?&clean:&orig;
                        double t=predict(ref,4);
                        int above=0;
                        Pair top{-1e20,0};
                        for(auto item:merged)if(item.first!=ref){
                            double v=predict(item.first,4);
                            if(!j && std::abs(v-item.second)>1e-10)std::abort();
                            above+=v>t;top=std::max(top,Pair(v,item.first));
                        }
                        std::fprintf(stderr,"noise %d %d %d %d %.12g\n",id,j,above,err(top.second),top.first-t);
                    }
                    grid=orig;evalgrid=nullptr;
                }
'''

def build():
    root=Path('cross510')
    shutil.copytree('map479',root)
    s=Path('defer479/m110d/appd_walsh.h').read_text()
    s=sub(s,'inline thread_local int probe_mode=0;', '''inline thread_local int probe_mode=0;
inline bool use_clean=false;
inline double trace_n;
inline std::vector<cplx> clean_bb;''')
    s=sub(s,'if(v!=refined && bq<0.32 && alt_wins){',
          'if(idx==6 || (idx==0 && std::getenv("ZERO510"))){')
    s=sub(s,'    auto predict=[&]', '    const std::vector<cplx>* evalgrid=nullptr;\n    auto predict=[&]')
    s=sub(s,'err+=std::norm(y[k]-g*a[k]);','err+=std::norm((evalgrid?*evalgrid:y)[k]-g*a[k]);')
    s=sub(s,'            std::map<uint64_t,double> cache;', '            auto baseStart=stamp();\n            std::map<uint64_t,double> cache;')
    s=sub(s,'            auto merged=cache;', '            auto merged=cache;\n            auto baseEnd=stamp();')
    i=s.index('                auto sharedBest=')
    j=s.index('            auto augmented=',i)
    s=s[:i]+audit+'            }\n'+s[j:]
    (root/'m110d/appd_walsh.h').write_text(s)
    subprocess.run(['g++','-O2','-std=c++17','-pthread','-Icross510','-DM110D_WALSH_FING_THR=2.0',
                    'cross510/bench.cpp','-o','cross510/probe'],check=True)

def test(t,exe='cross510/probe'):
    seed,fade,n,snr,zero,isolate=t
    def arm(shadow):
        env={k:v for k,v in os.environ.items() if not k.endswith(('479','510'))}
        env.update(FADE479=str(fade),NOISE479=str(n))
        if shadow:env['SHADOW479']='1'
        if zero:env['ZERO510']='1'
        if isolate:env['ISOLATE510']='1'
        p=subprocess.run([exe,str(seed),'short',str(snr),'-75','-20','.5','-6',
                          '300','2700','single','0'],env=env,capture_output=True,text=True,check=True,timeout=240)
        ref,data=p.stdout.splitlines()
        assert ref==fixture(seed)
        fields=data.split(' ')
        return fields[1:6]+fields[-1:],p.stderr.splitlines()
    a,aa=arm(False)
    b,bb=arm(True)
    assert a==b and [l for l in aa if l.startswith('word ')]==[l for l in bb if l.startswith('word ')]
    result={tag:[list(map(json.loads,l.split()[1:])) for l in bb if l.startswith(tag+' ')]
            for tag in ('cost','list','noise','extra')}
    result.update(t=t,endpoint=b[3],errors=(int(b[-1],16)^int(fixture(seed),16)).bit_count() if b[2]=='1' and len(b[-1])==len(fixture(seed)) else None)
    return result

cases=[(5101136,5100111,5102002,s,True,s==-1) for s in (-1,8)]+[(5101117,5100033,5102001,-1,False,False)]
if __name__=='__main__':
    build()
    with ThreadPoolExecutor(2) as pool:
        for t,r in zip(cases,pool.map(test,cases)):
            assert len(r['cost'])==1+t[4] and int(r['endpoint'])==360
            assert r['errors']==(47 if t==cases[0] else 0)
            print(json.dumps(r),flush=True)
