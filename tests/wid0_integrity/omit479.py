# SPDX-License-Identifier: GPL-3.0-or-later
"""Scratch only after confirm479.build(). Challenge a fixed block against
the refined list and radius-two Hamming neighborhood. Flag if any rival
beats the incoming word, including after any one four-symbol omission
from both fitting and evaluation. Skip folds with untrainable endpoints.
Never edit a word. Reference labels are for offline evaluation alone."""
from lock479 import Path,shutil,subprocess,sub,run,ThreadPoolExecutor,json

probe=r'''
            if(probe_mode==1 && (block-in.start_sym)/(channels*kWalshLen)==6){
                if(delay)std::abort();
                const auto& obs=received[timing_radius];
                // In this scope first is a list. Reconstruct the sample offset.
                int skip=(guard+stride-1)/stride, width=kWalshLen*in.sps/stride;
                std::array<int,41> edge{};
                for(int i=0;i<=40;i++)edge[i]=std::clamp(i*width-skip,0,count);
                std::vector<double> aa(count+1);
                std::vector<cplx> ay(count+1);
                auto scan=[&](uint64_t w){
                    double native=predict(w,4);
                    for(int k=0;k<count;k++){
                        aa[k+1]=aa[k]+std::norm(a[k]);
                        ay[k+1]=ay[k]+std::conj(a[k])*obs[k];
                    }
                    std::array<double,38> sc{};
                    for(int z=-1;z<=36;z++){
                        int l=z<0?0:edge[z],r=z<0?0:edge[z+4];
                        double sum=0;
                        for(int i=0;i<40;i++){
                            int p=edge[i],q=edge[i+1];
                            if(q<=p || (z>=0 && i>=z && i<z+4))continue;
                            double den=0;
                            cplx num{};
                            auto add=[&](int x,int y){
                                if(y<=x)return;
                                den+=aa[y]-aa[x];num+=ay[y]-ay[x];
                            };
                            auto use=[&](int x,int y){add(x,std::min(y,l));add(std::max(x,r),y);};
                            int lo=i*width-skip,hi=lo+width;
                            use(std::max(0,lo-4*width),lo-guard/stride);
                            use(hi+guard/stride,std::min(count,hi+4*width));
                            if(den<=1e-12){sum=-1e20;break;}
                            auto g=num/den;
                            sum+=2*std::real(std::conj(g)*(ay[q]-ay[p]))-std::norm(g)*(aa[q]-aa[p]);
                        }
                        sc[z+1]=sum/(energy[timing_radius]+1e-12);
                    }
                    if(std::abs(sc[0]-native)>1e-9)std::abort();
                    return sc;
                };
                auto orig=scan(initial);
                for(int src=0;src<=1;src++){
                    std::array<double,38> gap;
                    gap.fill(-1e20);
                    std::array<uint64_t,38> win{};
                    int tested=0;
                    auto visit=[&](uint64_t w){
                        if(w==initial)return;
                        auto v=scan(w);
                        tested++;
                        for(int j=0;j<38;j++){
                            if((v[j]<-1e8)!=(orig[j]<-1e8))std::abort();
                            if(v[j]-orig[j]>gap[j]){gap[j]=v[j]-orig[j];win[j]=w;}
                        }
                    };
                    if(!src){for(auto w:second)visit(w);}
                    else for(int i=0;i<40;i++){
                        auto w=initial^(1ULL<<i);
                        visit(w);
                        for(int j=i+1;j<40;j++)visit(w^(1ULL<<j));
                    }
                    int valid=0,flips=0,peak=0;
                    for(int j=1;j<38;j++)if(orig[j]>-1e8){
                        valid++;flips+=gap[j]>1e-10;
                        if(!peak || gap[j]>gap[peak])peak=j;
                    }
                    std::fprintf(stderr,"omit %d %d %d %d %.12g %d %.12g %d\n",
                        src,tested,valid,flips,gap[0],peak-1,gap[peak],
                        __builtin_popcountll(win[peak]^initial));
                }
            }'''

def build():
    root=Path('omit479')
    shutil.copytree('confirm479',root)
    h=root/'m110d/appd_walsh.h'
    s=sub(h.read_text(),'if(v!=refined){','if(idx==6){')
    mark='            auto merged=cache;'
    h.write_text(sub(s,mark,mark+probe))
    subprocess.run(['g++','-O2','-std=c++17','-pthread','-Iomit479','-DM110D_WALSH_FING_THR=2.0',
                    'omit479/bench.cpp','-o','omit479/probe'],check=True)

def test(pair):
    seed,n=pair
    r=run(n,{'COUNT479':'1','SHADOW479':'1'},'omit479/probe',seed,4791001)
    words=[l.split()[2:] for l in r[-1] if l.startswith('word 6 ')]
    rows=[list(map(json.loads,l.split()[1:])) for l in r[-1] if l.startswith('omit ')]
    if rows:assert len(rows)==2 and rows[1][1]==820 and len(words)==1
    return [pair,r[1:5],words,rows]

if __name__=='__main__':
    build()
    with ThreadPoolExecutor(2) as pool:
        for row in pool.map(test,[(s,n) for s in (4795418,4795538) for n in (4795009,4795012)]):
            print(json.dumps(row),flush=True)
