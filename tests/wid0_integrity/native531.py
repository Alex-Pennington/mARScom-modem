# SPDX-License-Identifier: GPL-3.0-or-later
"""Scratch-only SHORT native proposal generator. It never alters decoder output.
Compare the stock result with prior stock before using any proposal."""
from pathlib import Path
from shutil import copytree
from prepare530 import compile_probe
from trace529 import root, change

dest = Path('native531')
globals531 = r'''
#include <vector>
#include <cstdint>
#include <array>
struct Proposal531 {
    long index;
    uint64_t stock, refined, parent, wide, pick;
    std::vector<std::pair<uint64_t,std::array<double,3>>> scores;
};
inline std::vector<Proposal531> proposals;
inline int size531;
inline long long pre_ns, parent_ns, local_ns, vote_ns;
inline double gains531[2][4]{};
'''

# Uniform cubic spline. Only interior samples more than 60 samples
# from either edge enter the test, so natural ends suffice here.
preamble = r'''
        if(path_delay && size531){
            auto start=stamp();
            if(sps_!=4 || fixed_chips_.size()!=288)std::abort();
            constexpr int N=1152+128, K=1152-208;
            std::vector<cplx> x(N),m(N);
            auto h=srrc_taps(4,8,kRolloff);
            for(int k=0;k<288;k++)
                for(int i=0;i<65;i++)
                    for(int j=0;j<65;j++)
                        x[4*k+i+j]+=psk8(fixed_chips_[k])*h[i]*h[j];
            std::vector<double> u(N);
            for(int i=1;i<N-1;i++){
                u[i]=1/(4-u[i-1]);
                m[i]=(6.*(x[i-1]-2.*x[i]+x[i+1])-m[i-1])*u[i];
            }
            for(int i=N-2;i>0;i--)m[i]-=u[i]*m[i+1];
            auto interp=[&](int q){
                int i=q/4;
                double b=(q%4)*.25,a=1-b;
                return a*x[i]+b*x[i+1]+((a*a*a-a)*m[i]+(b*b*b-b)*m[i+1])/6.;
            };
            std::vector<std::vector<cplx>> basis(26,std::vector<cplx>(K));
            for(int k=0;k<K;k++){
                int q=4*(k+104+64);
                for(int t=-4;t<=4;t++)basis[t+4][k]=interp(q-t);
                for(int t=-8;t<=8;t++)basis[t+17][k]=interp(q-t-4*path_delay);
            }
            double train[10][4]{},test[10][4]{},energy=0;
            for(long sf:recovery_frames_){
                std::vector<cplx> y(K);
                for(int k=0;k<K;k++){
                    y[k]=at(spos(sf+(k+104)/4.));
                    energy+=std::norm(y[k]);
                }
                for(int d=0;d<10;d++)for(int f=0;f<4;f++){
                    int lo=f*(K/4),hi=lo+K/4;
                    double bestTrain=1e99,bestTest=0;
                    for(int t=0;t<9;t++){
                        const auto& a=basis[t];
                        const auto& b=basis[t+d+8];
                        cplx ab{},ay{},by{};
                        double aa=0,bb=0;
                        for(int k=0;k<K;k++)if(k<lo-32 || k>=hi+32){
                            aa+=std::norm(a[k]);ay+=std::conj(a[k])*y[k];
                            if(d){
                                bb+=std::norm(b[k]);ab+=std::conj(a[k])*b[k];
                                by+=std::conj(b[k])*y[k];
                            }
                        }
                        double det=aa*bb-std::norm(ab);
                        if(aa<=0 || (d && det<=1e-12))std::abort();
                        cplx g=d?(bb*ay-ab*by)/det:ay/aa;
                        cplx l=d?(aa*by-std::conj(ab)*ay)/det:cplx{};
                        // Training energy is common to all models within each fold.
                        double loss=-std::real(std::conj(g)*ay+std::conj(l)*by);
                        if(loss<bestTrain){
                            bestTrain=loss;bestTest=0;
                            for(int k=lo;k<hi;k++)
                                bestTest+=std::norm(y[k]-a[k]*g-b[k]*l);
                        }
                    }
                    train[d][f]+=bestTrain;test[d][f]+=bestTest;
                }
            }
            int shared=1;
            auto sum=[](const double* p){return p[0]+p[1]+p[2]+p[3];};
            for(int d=2;d<=9;d++)if(sum(test[d])<sum(test[shared]))shared=d;
            for(int f=0;f<4;f++){
                int nested=1;
                for(int d=2;d<=9;d++)if(train[d][f]<train[nested][f])nested=d;
                gains531[0][f]=(test[0][f]-test[shared][f])/energy;
                gains531[1][f]=(test[0][f]-test[nested][f])/energy;
            }
            pre_ns+=stamp()-start;
        }
'''

proposal = r'''
    if(size531 && best.second!=initial){
        auto start=stamp();
        // Reuse all ranked first-pass words. Insert refined-only paths
        // before the explicit initial entry, preserving duplicate semantics.
        std::set<uint64_t> seen;
        bool removed=false;
        for(auto& p:ranked){
            if(!removed && p.second==initial){removed=true;continue;}
            seen.insert(p.second);
        }
        walsh_visit_paths(ref1,ref2,code,[&](const auto& bits){
            auto w=pack(bits);
            if(seen.insert(w).second)ranked.emplace_back(score(w),w);
        });
        std::sort(ranked.rbegin(),ranked.rend());
        auto wide=ranked.front();
        auto now=stamp();
        parent_ns+=now-start;
        if(size531==4){
            auto best=wide;
            SEARCH531
            wide=best;
            local_ns+=stamp()-now;
        }
        start=stamp();
        Proposal531 rec{(block-in.start_sym)/(channels*kWalshLen),best.second,
                        initial,ranked.front().second,wide.second,best.second,{}};
        std::set<uint64_t> pool{rec.stock,rec.refined,rec.parent,rec.wide};
        for(auto w:pool)
            rec.scores.push_back({w,{predict(w,-1),predict(w,0),predict(w,1)}});
        for(auto& x:rec.scores){
            bool wins=true;
            for(auto& y:rec.scores)if(x.first!=y.first)
                for(int j=0;j<3;j++)wins&=(x.second[j]-y.second[j]>1e-10);
            if(wins)rec.pick=x.first;
        }
        proposals.push_back(std::move(rec));
        vote_ns+=stamp()-start;
    }
'''

report = r'''
        // Linux process-specific peak after exec, independent of Python parent RSS.
        std::ifstream status("/proc/self/status");
        std::string field;
        long peak=0;
        while(status>>field){
            if(field=="VmHWM:"){status>>peak;break;}
            std::getline(status,field);
        }
        std::printf("cost %lld %lld %lld %lld %ld\n",pre_ns,parent_ns,local_ns,vote_ns,peak);
        for(auto& g:gains531)
            std::printf("guard %.17g %.17g %.17g %.17g\n",g[0],g[1],g[2],g[3]);
        for(auto& r:proposals){
            std::printf("proposal %ld %lu %lu %lu %lu %lu\n",r.index,r.stock,
                        r.refined,r.parent,r.wide,r.pick);
            for(auto& p:r.scores)
                std::printf("scores %ld %lu %.17g %.17g %.17g\n",r.index,p.first,
                            p.second[0],p.second[1],p.second[2]);
        }
'''


def build():
    dest.mkdir(mode=0o700)
    for d in ['channel','m110d']:
        copytree(root/d,dest/d)
    bench = globals531+(root/'bench.cpp').read_text()
    key = '        auto w=stamp(CLOCK_MONOTONIC),c=stamp();'
    bench = change(bench,key,'''        size531=std::stoi(std::getenv("SIZE531"));
        if(std::string(argv[11])!="0" || (size531 && size531!=3 && size531!=4))return 5;
'''+key)
    key = '        std::puts("");'
    (dest/'bench.cpp').write_text(change(bench,key,key+report))
    rx = dest/'m110d/appd_rx.h'
    key = '        return path_delay;'
    rx.write_text(change(rx.read_text(),key,preamble+key))
    h = dest/'m110d/appd_walsh.h'
    s = change(h.read_text(),'if(expand524){ref1=s1;ref2=s2;}',
               'if(size531){ref1=s1;ref2=s2;}')
    # No traces or per-block output during measurements.
    a = s.index('        std::fprintf(stderr,"quality ')
    b = s.index('        if (weak_block && v != refined)',a)
    s = s[:a]+s[b:]
    loop = s[s.index('    for (int i = 0; i < std::min(shortlist'):s.index('    auto predict=')]
    key = '    if(profile526){'
    assert 'const uint64_t parent' in loop
    h.write_text(change(s,key,proposal.replace('SEARCH531',loop)+key))
    compile_probe(dest)


if __name__=='__main__':
    build()
