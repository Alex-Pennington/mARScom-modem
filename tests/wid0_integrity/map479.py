# SPDX-License-Identifier: GPL-3.0-or-later
"""Offline block-6 counterfactuals. Requires confirm479.build() in scratch.
Reproduce rejected retry only for tracing. Freeze synchronization, path,
lists and incoming word. Enumerate 820 neighbors. For exact controls freeze
the strongest noisy neighbor as rival. Reference bits never change receiver
output. Four-symbol concentration test uses >50% of positive contributions.
Report gaps normalized to original energy across all interventions."""
from lock479 import Path,shutil,subprocess,sub,run,ThreadPoolExecutor,json

audit=r'''
                if(probe_mode==1 && idx==6){
                    if(delay)std::abort();
                    auto& obs=received[timing_radius];
                    auto orig=obs,clean=obs;
                    int start=((guard+stride-1)/stride)*stride, width=kWalshLen*in.sps/stride;
                    std::array<double,40> fade{};
                    std::array<int,40> n{};
                    auto bin=[&](int k){return (start/stride+k)/width;};
                    for(int k=0;k<count;k++){
                        auto get=[&](){return in.sample(block+(start+stride*k)/(in.sps*in.clock_ratio),timing);};
                        if(std::abs(get()-orig[k])>1e-12)std::abort();
                        use_clean=true;
                        clean[k]=get();
                        use_clean=false;
                        fade.at(bin(k))+=std::norm(appe::trace_gain.at(std::lround(trace_n)));
                        n.at(bin(k))++;
                    }
                    std::vector<uint64_t> near;
                    for(int i=0;i<40;i++){
                        auto w=initial^(1ULL<<i);
                        near.push_back(w);
                        for(int j=i+1;j<40;j++)near.push_back(w^(1ULL<<j));
                    }
                    uint64_t rival=initial;
                    for(int j=0;j<=1;j++){
                        obs=j?clean:orig;
                        double t=predict(ref,4),u=predict(initial,4);
                        if(!j && (std::abs(t-truth)>1e-10 || std::abs(u-base.first)>1e-10))std::abort();
                        int nt=0,nu=0,na=0;
                        std::pair<double,uint64_t> top{-1e20,0};
                        for(auto w:near){
                            double v=predict(w,4);
                            nt+=v>t; nu+=v>u;
                            top=std::max(top,std::make_pair(v,w));
                        }
                        for(auto item:merged)na+=predict(item.first,4)>t;
                        if(!j && na!=ahead)std::abort();
                        if(!j && initial==ref)rival=top.second;
                        std::fprintf(stderr,"near %d %d %d %d %d %d %.12g %.12g\n",
                            j,err(initial),nt,nu,err(top.second),na,top.first-t,u-t);
                    }
                    for(int j=0;j<4;j++){
                        obs=j&1?clean:orig; // training
                        eval_y=j&2?&clean:&orig;
                        double t=predict(ref,4);
                        auto lt=loss; auto dt=dibit;
                        double gap=predict(rival,4)-t;
                        std::fprintf(stderr,"gap %d %.12g\n",j,gap);
                        if(j==0 || j==3)for(int i=0;i<40;i++)
                            std::fprintf(stderr,"term %d %d %d %.12g %d %.12g\n",j,i,n[i],
                                fade[i]/std::max(1,n[i]),int(dt[i]!=dibit[i]),
                                (lt[i]-loss[i])/(energy[timing_radius]+1e-12));
                    }
                    eval_y=nullptr;
                    for(int i=0;i<=36;i++){
                        for(int k=0;k<count;k++)obs[k]=(bin(k)>=i && bin(k)<i+4)?clean[k]:orig[k];
                        double t=predict(ref,4);
                        std::fprintf(stderr,"strip %d %.12g\n",i,predict(rival,4)-t);
                    }
                    obs=orig;
                }'''

def build():
    root=Path('map479')
    shutil.copytree('confirm479',root)
    ch=root/'channel/appe_channel.h'
    s=sub(ch.read_text(),'inline std::vector<double> apply(','''inline std::vector<double> clean_audio;
inline std::vector<cd> trace_gain;
inline std::vector<double> apply(''')
    s=sub(s,'            for (size_t s = (size_t)L;', '''            trace_gain=g;
            for (size_t s = (size_t)L;''')
    ch.write_text(sub(s,'    st.noise_var = 0;', '''    clean_audio=y;
    run_biquads(audio_filter(c,fs),clean_audio);
    st.noise_var = 0;'''))
    rx=root/'m110d/appd_rx.h'
    s=sub(rx.read_text(),'    cplx at(double n) const {','''    cplx at(double n) const {
        trace_n=n;
        const auto& samples=use_clean?clean_bb:y_;''')
    rx.write_text(sub(s,'y_[i] * (1 - f) + y_[i + 1] * f : y_[i];',
                        'samples[i] * (1 - f) + samples[i + 1] * f : samples[i];'))
    b=root/'bench.cpp'
    b.write_text(sub(b.read_text(),'    if(mode=="null"){','''    if(mode!="single")std::abort();
    clean_bb=to_baseband(appe::clean_audio,kSampleRate,4);
    if(clean_bb.size()!=audio.size())std::abort();
    if(mode=="null"){'''))
    h=root/'m110d/appd_walsh.h'
    s=sub(h.read_text(),'inline thread_local int probe_mode=0;', '''inline thread_local int probe_mode=0;
inline bool use_clean=false;
inline double trace_n;
inline std::vector<cplx> clean_bb;''')
    s=sub(s,'if(v!=refined){','if(idx==6){')
    s=sub(s,'    auto score = [&](uint64_t word) {','''    std::array<int,40> dibit{};
    std::array<double,40> loss{};
    const std::vector<cplx>* eval_y=nullptr;
    auto score = [&](uint64_t word) {''')
    s=sub(s,'            const auto& direct = bank[i][d][0];','''            dibit[i]=d;
            const auto& direct = bank[i][d][0];''')
    s=sub(s,'for(int k=std::max(lo,0);k<std::min(hi,count);k++)err+=std::norm(y[k]-g*a[k]);',
          '''loss[i]=0;
                for(int k=std::max(lo,0);k<std::min(hi,count);k++){
                    double e=std::norm((eval_y?*eval_y:y)[k]-g*a[k]);
                    err+=e;loss[i]+=e;
                }''')
    mark='                for(auto item:merged)ahead+=item.second>truth;'
    h.write_text(sub(s,mark,mark+audit))
    subprocess.run(['g++','-O2','-std=c++17','-pthread','-Imap479','-DM110D_WALSH_FING_THR=2.0',
                    'map479/bench.cpp','-o','map479/probe'],check=True)

def test(pair):
    seed,n=pair
    r=run(n,{'COUNT479':'1','SHADOW479':'1'},'map479/probe',seed,4791001)
    def rows(tag):
        return [list(map(json.loads,l.split()[1:])) for l in r[-1] if l.startswith(tag+' ')]
    near=rows('near')
    gaps=dict(rows('gap'))
    strips=dict(rows('strip'))
    terms=rows('term')
    assert len(near)==2 and len(terms)==80 and len(gaps)==4 and len(strips)==37,(pair,r[:5],rows('mode'))
    for j in (0,3):
        assert abs(sum(t[-1] for t in terms if t[0]==j)-gaps[j])<1e-9
    t=[v for v in terms if v[0]==0]
    weak=sorted((i for i in range(40) if t[i][2]),key=lambda i:t[i][3])[:10]
    diff=[i for i in range(40) if t[i][4]]
    pos=[max(v[-1],0) for v in t]
    mass=sum(pos)
    hot=max(range(37),key=lambda i:sum(pos[i:i+4]))
    return dict(pair=pair,out=r[1:5],near=near,gaps=gaps,weak=weak,diff=diff,
                power=[min(v[3] for v in t if v[2]),max(v[3] for v in t)],support=[v[2] for v in t],
                hot=hot,share=sum(pos[hot:hot+4])/mass if mass else None,
                weak_share=sum(pos[i] for i in weak)/mass if mass else None,
                stripped=[min(strips,key=strips.get),min(strips.values()),max(strips.values()),
                          sum(v<0 for v in strips.values())],terms=terms,strips=strips)

if __name__=='__main__':
    build()
    with ThreadPoolExecutor(2) as pool:
        for result in pool.map(test,[(s,n) for s in (4795418,4795538) for n in (4795009,4795012)]):
            print(json.dumps(result),flush=True)
