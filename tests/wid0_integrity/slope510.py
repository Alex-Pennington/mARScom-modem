# SPDX-License-Identifier: GPL-3.0-or-later
"""Run after cross510.build(). Extend only generated words by one flip.
Fixed local linear gain fit over +/-12 Walsh symbols, triangular weights.
No decision feedback. Use matched sample times, central and guard exclusions.
Reject an inferior winner on either bad block or any control regression."""
from cross510 import Path,shutil,subprocess,sub,ThreadPoolExecutor,json,cases,test

audit=r'''
                auto shellStart=stamp();
                for(auto item:gen)for(int b=0;b<40;b++)cv(item.first^(1ULL<<b));
                auto fitStart=stamp();
                std::map<W,double> smooth;
                auto linear=[&](W w){
                    score(w);
                    double loss=0;
                    for(int i=0;i<40;i++){
                        int lo=i*width-skip,hi=lo+width;
                        double s0=0,s1=0,s2=0;
                        cplx u{},v{};
                        auto dx=[&](int k){return (k-lo+0.5)/width-0.5;};
                        for(int k=std::max(0,lo-12*width);k<std::min(count,hi+12*width);k++){
                            if(k>=lo-guard/stride && k<hi+guard/stride)continue;
                            double t=dx(k),weight=1-std::abs(t)/12.5;
                            double e=weight*std::norm(a[k]);
                            s0+=e;s1+=e*t;s2+=e*t*t;
                            cplx q=weight*std::conj(a[k])*obs[k];
                            u+=q;v+=t*q;
                        }
                        double det=s0*s2-s1*s1;
                        if(det<=1e-10)std::abort();
                        auto g=(s2*u-s1*v)/det,d=(s0*v-s1*u)/det;
                        for(int k=std::max(0,lo);k<std::min(count,hi);k++)
                            loss+=std::norm(obs[k]-(g+d*dx(k))*a[k]);
                    }
                    return 1-loss/(energy[timing_radius]+1e-12);
                };
                for(auto item:cache)smooth[item.first]=linear(item.first);
                auto finish=stamp();
                W ref=0;
                if(size_t(40*(id+1))>audit_bits.size())std::abort();
                for(int k=0;k<40;k++)ref|=W(audit_bits.at(id*40+(k+6)%40))<<k;
                auto err=[&](W w){return __builtin_popcountll(w^ref);};
                std::fprintf(stderr,"extra %d %lld %lld\n",id,fitStart-shellStart,finish-fitStart);
                for(int j=0;j<2;j++){
                    double truth=j?linear(ref):predict(ref,4);
                    for(int p=0;p<3;p++){
                        const auto& words=p==0?merged:p==1?expanded:cache;
                        Pair top{-1e20,0},rival=top;
                        int ahead=0,closest=40;
                        for(auto item:words){
                            W w=item.first;double v=j?smooth.at(w):item.second;
                            closest=std::min(closest,err(w));
                            top=std::max(top,Pair(v,w));
                            if(w!=ref)rival=std::max(rival,Pair(v,w));
                            ahead+=v>truth;
                        }
                        std::fprintf(stderr,"list %d %d %zu %d %d %d %.12g\n",
                            id,j*3+p,words.size(),closest,ahead,err(top.second),rival.first-truth);
                    }
                }
'''

def build():
    root=Path('slope510')
    shutil.copytree('cross510',root)
    h=root/'m110d/appd_walsh.h'
    s=h.read_text()
    i=s.index('                // Alternative:')
    j=s.index('            auto augmented=',i)
    h.write_text(s[:i]+audit+'            }\n'+s[j:])
    subprocess.run(['g++','-O2','-std=c++17','-pthread','-Islope510','-DM110D_WALSH_FING_THR=2.0',
                    'slope510/bench.cpp','-o','slope510/probe'],check=True)

def check(t):return test(t,'slope510/probe')

if __name__=='__main__':
    build()
    with ThreadPoolExecutor(2) as pool:
        for t,r in zip(cases,pool.map(check,cases)):
            assert len(r['extra'])==1+t[4] and int(r['endpoint'])==360
            assert r['errors']==(47 if t==cases[0] else 0)
            print(json.dumps(r),flush=True)
