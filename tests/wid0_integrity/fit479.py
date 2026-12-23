# SPDX-License-Identifier: GPL-3.0-or-later
"""After noise479.build(). Diagnostic factorial using same ten noisy views.
Rows give count strictly ahead and maximum wrong minus truth for each mode.
No clean sample or transmitted template is used for a receiver choice."""
from noise479 import Path,shutil,subprocess,sub,fixture,ThreadPoolExecutor,os,json

def build():
    root=Path('fit479')
    shutil.copytree('noise479',root)
    h=root/'m110d/appd_walsh.h'
    s=h.read_text()
    start=s.index('                    double base_energy=')
    end=s.index('                    obs=orig;',start)
    s=s[:start]+r'''
                    double base_energy=energy[timing_radius];
                    std::vector<std::vector<cplx>> view{orig};
                    for(int j=0;j<int(frozen_audio.size());j++){
                        alt_input=j;
                        auto v=orig;
                        for(int k=0;k<count;k++){
                            int offset=((guard+stride-1)/stride)*stride+stride*k;
                            v[k]=in.sample(block+offset/(in.sps*in.clock_ratio),timing);
                        }
                        view.push_back(v);
                    }
                    alt_input=-1;
                    for(int k=0;k<count;k++)
                        if(std::abs(view[2][k]-(orig[k]+view[1][k])*0.5)>1e-11)std::abort();
                    score(ref);
                    auto known=a;
                    constexpr int J=11;
                    if(view.size()!=J)std::abort();
                    double total[J]={},baseline[J][4]={},top[J][4];
                    int ahead2[J][4]={};
                    for(int j=0;j<J;j++){
                        for(auto v:view[j])total[j]+=std::norm(v);
                        for(auto& v:top[j])v=-1e20;
                    }
                    int width=kWalshLen*in.sps/stride;
                    auto calc=[&](uint64_t w){
                        score(w);
                        double loss[J][4]={};
                        for(int i=0;i<channels;i++){
                            int lo=i*width-(guard+stride-1)/stride,hi=lo+width;
                            cplx gain[J][2]={};
                            for(int t=0;t<2;t++){
                                const auto& x=t?known:a;
                                double norm=0;
                                for(int k=std::max(0,lo-4*width);k<std::min(count,hi+4*width);k++){
                                    if(k>=lo-guard/stride && k<hi+guard/stride)continue;
                                    norm+=std::norm(x[k]);
                                    for(int j=0;j<J;j++)gain[j][t]+=std::conj(x[k])*view[j][k];
                                }
                                if(norm<1e-12)std::abort();
                                for(int j=0;j<J;j++)gain[j][t]/=norm;
                            }
                            for(int j=0;j<J;j++)for(int m=0;m<4;m++){
                                cplx g=gain[m>=2?2:j][m%2];
                                for(int k=std::max(0,lo);k<std::min(hi,count);k++)
                                    loss[j][m]+=std::norm(view[j][k]-g*a[k]);
                            }
                        }
                        if(std::abs(1-loss[0][0]/(total[0]+1e-12)-merged.at(w))>1e-10)std::abort();
                        for(int j=0;j<J;j++){
                            if(w==ref){
                                for(int m=0;m<4;m++)baseline[j][m]=loss[j][m];
                                continue;
                            }
                            for(int m=0;m<4;m++){
                                double d=(baseline[j][m]-loss[j][m])/(total[j]+1e-12);
                                top[j][m]=std::max(top[j][m],d);
                                ahead2[j][m]+=d>0;
                            }
                        }
                    };
                    calc(ref);
                    for(auto item:merged)if(item.first!=ref)calc(item.first);
                    for(int j=0;j<J;j++){
                        std::fprintf(stderr,"fit %d",j);
                        for(int m=0;m<4;m++)std::fprintf(stderr," %d %.12g",ahead2[j][m],top[j][m]);
                        std::fprintf(stderr,"\n");
                    }
'''+s[end:]
    h.write_text(s)
    subprocess.run(['g++','-O2','-std=c++17','-pthread','-Ifit479','-DM110D_WALSH_FING_THR=2.0',
                    'fit479/bench.cpp','-o','fit479/probe'],check=True)

def run(pair):
    seed,fade=pair
    env=dict(os.environ,FADE479=str(fade),NOISE479='4790011',INDEX479='6',SHADOW479='1')
    p=subprocess.run(['fit479/probe',str(seed),'short','-1','-75','-20','.5','-6','300','2700','single','10'],
                     env=env,capture_output=True,text=True,check=True,timeout=240)
    ref,a,b=p.stdout.splitlines()
    assert ref==fixture(seed) and a.split()[1:6]==b.split()[1:6] and a.split()[-1]==b.split()[-1]
    rows=[list(map(json.loads,l.split()[1:])) for l in p.stderr.splitlines() if l.startswith('fit ')]
    assert [r[0] for r in rows]==list(range(11))
    assert rows[0][1:5:2]==([58,26] if seed==4793027 else [0,0])
    assert rows[2][1:5]==rows[2][5:9]
    return seed,rows

if __name__=='__main__':
    build()
    with ThreadPoolExecutor(2) as pool:
        for result in pool.map(run,[(4793027,4790011),(4793058,4791001)]):
            print(json.dumps(result),flush=True)
