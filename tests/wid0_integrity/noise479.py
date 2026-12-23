# SPDX-License-Identifier: GPL-3.0-or-later
"""Run once after model479.build() in private scratch. No receiver feedback.
Freeze original acquisition, timing, candidate lists and faded waveform.
Compare best incorrect minus truth, original best incorrect minus truth,
count ahead, winner errors and errors of the original strongest competitor.
The eight matched fresh noise draws are conditional, not new channels."""
from model479 import Path,shutil,subprocess,sub,fixture,ThreadPoolExecutor,os,json

def build():
    root=Path('noise479')
    shutil.copytree('model479',root,dirs_exist_ok=True)
    ch=root/'channel/appe_channel.h'
    s=sub(ch.read_text(),'inline std::vector<double> apply(','''inline double polarity=1;
inline std::vector<double> apply(''')
    ch.write_text(sub(s,'s += sd * rng.normal();','s += polarity * sd * rng.normal();'))
    rx=root/'m110d/appd_rx.h'
    s=sub(rx.read_text(),'    cplx at(double n) const {','''    cplx at(double n) const {
        const auto& samples=alt_input<0 ? y_ : frozen_audio.at(alt_input);''')
    rx.write_text(sub(s,'y_[i] * (1 - f) + y_[i + 1] * f : y_[i];',
                        'samples[i] * (1 - f) + samples[i + 1] * f : samples[i];'))
    b=root/'bench.cpp'
    b.write_text(sub(b.read_text(),'    if(mode=="null"){',r'''    for(int j=0;j<10;j++){
        appe::polarity=j==0 ? -1 : j==1 ? 0 : 1;
        if(j>=2)setenv("NOISE479",std::to_string(4794001+j-2).c_str(),1);
        auto test=appe::apply(burst(payload,0),kSampleRate,cfg,stats);
        if(test.size()!=audio.size())std::abort();
        frozen_audio.push_back(to_baseband(test,kSampleRate,4));
    }
    if(mode=="null"){'''))
    h=root/'m110d/appd_walsh.h'
    s=sub(h.read_text(),'inline thread_local int probe_mode=0;', '''inline thread_local int probe_mode=0;
inline int alt_input=-1;
inline std::vector<std::vector<cplx>> frozen_audio;''')
    s=sub(s,'for(int mode=1;mode<=3;++mode){','for(int mode:{1}){')
    s=sub(s,'                for(auto item:merged)ahead+=item.second>truth;',r'''                for(auto item:merged)ahead+=item.second>truth;
                if(probe_mode==1){
                    if(delay || !merged.count(ref))std::abort();
                    std::pair<double,uint64_t> rival{-1e20,0};
                    for(auto item:merged)if(item.first!=ref)
                        rival=std::max(rival,std::make_pair(item.second,item.first));
                    auto& obs=received[timing_radius];
                    auto orig=obs,rev=obs;
                    double base_energy=energy[timing_radius],mid=0;
                    for(int j=-1;j<int(frozen_audio.size());j++){
                        alt_input=j;
                        energy[timing_radius]=0;
                        for(int k=0;k<count;k++){
                            int start=((guard+stride-1)/stride)*stride;
                            obs[k]=in.sample(block+(start+stride*k)/(in.sps*in.clock_ratio),timing);
                            if(j==-1 && std::abs(obs[k]-orig[k])>1e-12)std::abort();
                            if(j==0)rev[k]=obs[k];
                            if(j==1)mid=std::max(mid,std::abs(obs[k]-0.5*(orig[k]+rev[k])));
                            energy[timing_radius]+=std::norm(obs[k]);
                        }
                        alt_input=-1;
                        double tr=predict(ref,4),gap=predict(rival.second,4)-tr;
                        int n=0;
                        std::pair<double,uint64_t> top{-1e20,0};
                        for(auto item:merged)if(item.first!=ref){
                            double v=predict(item.first,4);
                            if(j==-1 && std::abs(v-item.second)>1e-11)std::abort();
                            n+=v>tr;
                            top=std::max(top,std::make_pair(v,item.first));
                        }
                        std::fprintf(stderr,"noise %d %.12g %.12g %d %d %d %.12g %zu\n",
                            j,top.first-tr,gap,n,top.first>tr?err(top.second):0,err(rival.second),mid,merged.size());
                    }
                    obs=orig;
                    energy[timing_radius]=base_energy;
                }''')
    h.write_text(s)
    subprocess.run(['g++','-O2','-std=c++17','-pthread','-Inoise479','-DM110D_WALSH_FING_THR=2.0',
                    'noise479/bench.cpp','-o','noise479/probe'],check=True)

def run(pair):
    seed,fade=pair
    env=dict(os.environ,FADE479=str(fade),NOISE479='4790011',INDEX479='6',SHADOW479='1')
    p=subprocess.run(['noise479/probe',str(seed),'short','-1','-75','-20','.5','-6','300','2700','single','10'],
                     env=env,capture_output=True,text=True,check=True,timeout=240)
    ref,a,b=p.stdout.splitlines()
    assert ref==fixture(seed) and a.startswith('1 ') and b.startswith('0 ')
    assert a.split()[1:6]==b.split()[1:6] and a.split()[-1]==b.split()[-1]
    assert a.split()[3:5]==['1','360']
    rows=[list(map(json.loads,l.split()[1:])) for l in p.stderr.splitlines() if l.startswith('noise ')]
    assert [r[0] for r in rows]==list(range(-1,10))
    assert max(r[6] for r in rows)<1e-11 and len({r[7] for r in rows})==1
    if seed==4793027:
        assert rows[0][3:5]==[58,19] and abs(rows[0][1]-.005478965)<1e-8
    else:
        assert rows[0][3:5]==[0,0] and rows[0][1]<0
    return seed,rows

if __name__=='__main__':
    build()
    with ThreadPoolExecutor(2) as pool:
        for result in pool.map(run,[(4793027,4790011),(4793058,4791001)]):
            print(json.dumps(result),flush=True)
