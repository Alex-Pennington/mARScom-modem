# SPDX-License-Identifier: GPL-3.0-or-later
"""After slope510.build(). Separate gain window, weighting and slope.
Keep original first/refined union and control timings fixed. Report how
far down each score order one must search for a nearest path. Truth is
scored separately for offline diagnostics only. No added receiver paths."""
from slope510 import Path,shutil,subprocess,sub,ThreadPoolExecutor,json,cases,test

probe=r'''
                using W=uint64_t;
                using Pair=std::pair<double,W>;
                int id=(block-in.start_sym)/(channels*kWalshLen);
                if(size_t((id+1)*40)>audit_bits.size())std::abort();
                W ref=0;
                for(int k=0;k<40;k++)ref|=W(audit_bits.at(id*40+(k+6)%40))<<k;
                auto err=[&](W w){return __builtin_popcountll(w^ref);};
                auto eval=[&](W w){
                    score(w);
                    // Columns 0..3 are flat constant, tapered constant,
                    // flat linear and tapered linear at radius 12.
                    std::array<double,4> sc{};
                    for(int i=0;i<40;i++){
                        int lo=i*width-skip,hi=lo+width;
                        double den[2][3]={};cplx num[2][2]={};
                        auto dx=[&](int k){return (k-lo+0.5)/width-0.5;};
                        for(int k=std::max(0,lo-12*width);k<std::min(count,hi+12*width);k++){
                            if(k>=lo-guard/stride && k<hi+guard/stride)continue;
                            double t=dx(k),e=std::norm(a[k]);auto q=std::conj(a[k])*obs[k];
                            for(int j=0;j<2;j++){
                                double weight=j?1-std::abs(t)/12.5:1;
                                den[j][0]+=weight*e;den[j][1]+=weight*e*t;den[j][2]+=weight*e*t*t;
                                num[j][0]+=weight*q;num[j][1]+=weight*t*q;
                            }
                        }
                        for(int m=0;m<4;m++){
                            auto z=den[m%2];auto u=num[m%2];
                            double det=z[0]*z[2]-z[1]*z[1];
                            if(det<=1e-10)std::abort();
                            auto g=m<2?u[0]/z[0]:(z[2]*u[0]-z[1]*u[1])/det;
                            auto d=m<2?cplx{}:(z[0]*u[1]-z[1]*u[0])/det;
                            for(int k=std::max(0,lo);k<std::min(hi,count);k++)
                                sc[m]+=std::norm(obs[k]-(g+d*dx(k))*a[k]);
                        }
                    }
                    for(auto& v:sc)v=1-v/(energy[timing_radius]+1e-12);
                    return sc;
                };
                std::array<std::vector<Pair>,5> ranks;
                int nearest=40;
                for(auto item:merged){
                    auto w=item.first;
                    nearest=std::min(nearest,err(w));
                    ranks[0].emplace_back(item.second,w);
                    auto v=eval(w);
                    for(int m=0;m<4;m++)ranks[m+1].emplace_back(v[m],w);
                }
                auto tv=eval(ref);
                for(int m=0;m<5;m++){
                    auto& r=ranks[m];
                    std::sort(r.rbegin(),r.rend());
                    double t=m?tv[m-1]:predict(ref,4);
                    int above=0,rank=0,within=0;
                    double rival=-1e20;
                    for(int k=0;k<int(r.size());k++){
                        auto [v,w]=r[k];
                        if(err(w)==nearest && !rank)rank=k+1;
                        if(err(w)<=2)within++;
                        if(w!=ref){above+=v>t;rival=std::max(rival,v);}
                    }
                    std::fprintf(stderr,"extra %d %d %d %d %d %d %d %.12g\n",
                        id,m,above,err(r.front().second),nearest,rank,within,rival-t);
                }
'''

def build():
    root=Path('ablate510')
    shutil.copytree('slope510',root)
    h=root/'m110d/appd_walsh.h'
    s=h.read_text()
    i=s.index('                using W=uint64_t;')
    j=s.index('            auto augmented=',i)
    h.write_text(s[:i]+probe+'            }\n'+s[j:])
    subprocess.run(['g++','-O2','-std=c++17','-pthread','-Iablate510','-DM110D_WALSH_FING_THR=2.0',
                    'ablate510/bench.cpp','-o','ablate510/probe'],check=True)

def check(t):return test(t,'ablate510/probe')

if __name__=='__main__':
    build()
    with ThreadPoolExecutor(2) as pool:
        for t,r in zip(cases,pool.map(check,cases)):
            assert len(r['extra'])==5*(1+t[4]) and int(r['endpoint'])==360
            assert r['errors']==(47 if t==cases[0] else 0)
            print(json.dumps(r),flush=True)
