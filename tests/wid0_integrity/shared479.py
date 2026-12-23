# SPDX-License-Identifier: GPL-3.0-or-later
"""Shadow only after confirm479.build(). Single path. Fit gain to the mean
of the four possible shaped templates, excluding the target and its guard.
No decision or label affects the gain. Compare unchanged incoming word to
refined and Hamming-1/2 challengers. Any defeat on an exact control or any
uncaught wrong rejects the proposed consistency check."""
from lock479 import Path,shutil,subprocess,sub,run,ThreadPoolExecutor,json

probe=r'''
            if(probe_mode==1 && (block-in.start_sym)/(channels*kWalshLen)==6){
                if(delay)std::abort();
                const auto& obs=received[timing_radius];
                int skip=(guard+stride-1)/stride, width=kWalshLen*in.sps/stride;
                std::vector<cplx> shared(count),fit(count);
                for(int i=0;i<40;i++)for(int d=0;d<4;d++){
                    const auto& part=bank[i][d][0];
                    for(size_t k=0;k<part.samples.size();k++)shared[part.start+k]+=part.samples[k]*0.25;
                }
                for(int i=0;i<40;i++){
                    int lo=i*width-skip,hi=lo+width;
                    double den=0;cplx num{};
                    for(int k=std::max(0,lo-4*width);k<std::min(count,hi+4*width);k++){
                        if(k>=lo-guard/stride && k<hi+guard/stride)continue;
                        den+=std::norm(shared[k]);
                        num+=std::conj(shared[k])*obs[k];
                    }
                    if(den<1e-12)std::abort();
                    for(int k=std::max(lo,0);k<std::min(hi,count);k++)fit[k]=num/den;
                }
                auto value=[&](uint64_t w){
                    score(w);
                    double loss=0;
                    for(int k=0;k<count;k++)loss+=std::norm(obs[k]-fit[k]*a[k]);
                    return 1-loss/(energy[timing_radius]+1e-12);
                };
                double v0=value(initial);
                std::array<std::pair<double,uint64_t>,2> top{{{-1e20,0},{-1e20,0}}};
                int ahead[2]={};
                auto visit=[&](uint64_t w,int j){
                    if(w==initial)return;
                    double v=value(w);
                    top[j]=std::max(top[j],std::make_pair(v,w));ahead[j]+=v>v0;
                };
                for(auto w:second)visit(w,0);
                for(int i=0;i<40;i++){
                    auto w=initial^(1ULL<<i);
                    visit(w,1);
                    for(int j=i+1;j<40;j++)visit(w^(1ULL<<j),1);
                }
                if(audit_bits.size()<280)std::abort();
                uint64_t ref=0;
                for(int k=0;k<40;k++)ref|=uint64_t(audit_bits.at(240+(k+6)%40))<<k;
                auto err=[&](uint64_t w){return __builtin_popcountll(w^ref);};
                std::fprintf(stderr,"shared %d %.12g",err(initial),v0-value(ref));
                for(int j=0;j<2;j++)std::fprintf(stderr," %d %.12g %d",ahead[j],top[j].first-v0,err(top[j].second));
                std::fprintf(stderr,"\n");
            }'''

def build():
    root=Path('shared479')
    shutil.copytree('confirm479',root)
    h=root/'m110d/appd_walsh.h'
    s=sub(h.read_text(),'if(v!=refined){','if(idx==6){')
    mark='            auto merged=cache;'
    h.write_text(sub(s,mark,mark+probe))
    subprocess.run(['g++','-O2','-std=c++17','-pthread','-Ishared479','-DM110D_WALSH_FING_THR=2.0',
                    'shared479/bench.cpp','-o','shared479/probe'],check=True)

def test(pair):
    seed,n=pair
    r=run(n,{'COUNT479':'1','SHADOW479':'1'},'shared479/probe',seed,4791001)
    rows=[list(map(json.loads,l.split()[1:])) for l in r[-1] if l.startswith('shared ')]
    assert len(rows)==1 and rows[0][0]==r[4]
    return [pair,r[1:5],rows[0]]

if __name__=='__main__':
    build()
    with ThreadPoolExecutor(2) as pool:
        for row in pool.map(test,[(s,n) for s in (4795418,4795538) for n in (4795009,4795012)]):
            print(json.dumps(row),flush=True)
