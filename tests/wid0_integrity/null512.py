# SPDX-License-Identifier: GPL-3.0-or-later
"""Private null grids through the same filters and frozen receiver lock.
After auditshift510.build(). No change to the modem or original cache.
"""
from auditshift510 import Path,sub,shutil,subprocess,Grid,np,os

target=(5107032,5106103,5113003,8)
root=Path('null512')

def build():
    shutil.copytree('auditshift510',root)
    h=root/'m110d/appd_walsh.h'
    s=sub(h.read_text(),'inline std::vector<cplx> clean_bb;', '''inline std::vector<cplx> clean_bb;
inline std::vector<std::vector<cplx>> null_bank;''')
    i=s.index('                std::string path="grid510/private/')
    j=s.index('            auto augmented=',i)
    s=s[:i]+'''                std::string path="null512/"+std::to_string(id)+".private";
                FILE* out=std::fopen(path.c_str(),"wbx");
                if(!out)std::abort();
                auto emit=[&](const auto& v){
                    if(std::fwrite(v.data(),sizeof(v[0]),v.size(),out)!=v.size())std::abort();
                };
                emit(obs);
                use_clean=true;
                std::vector<cplx> y(count);
                auto capture=[&](){
                    for(int k=0;k<count;k++)
                        y[k]=in.sample(block+(skip+k)*stride/(in.sps*in.clock_ratio),timing);
                    emit(y);
                };
                capture();
                for(auto& x:null_bank){
                    x.swap(clean_bb);
                    capture();
                    x.swap(clean_bb);
                }
                use_clean=false;
                if(std::fclose(out))std::abort();
            }
'''+s[j:]
    s=sub(s,'if(idx==std::atoi(std::getenv("BLOCK510"))){','if(idx>=4 && idx<=6){')
    h.write_text(s)
    b=root/'bench.cpp'
    b.write_text(sub(b.read_text(),'    if(clean_bb.size()!=audio.size())std::abort();','''
    for(int i=0;i<=12;++i){
        appe::Rng noise(i?5120000+i:std::stoi(std::getenv("NOISE479")),1);
        std::vector<double> x(audio.size());
        for(auto &v:x)v=noise.normal()*(i?1.:std::sqrt(stats.noise_var));
        appe::run_biquads(appe::audio_filter(cfg,kSampleRate),x);
        null_bank.push_back(to_baseband(x,kSampleRate,4));
        if(null_bank.back().size()!=clean_bb.size())std::abort();
    }'''))
    subprocess.run(['g++','-O2','-std=c++17','-pthread','-Inull512','-DM110D_WALSH_FING_THR=2.0',
                    'null512/bench.cpp','-o','null512/probe'],check=True)

def nulls(z):
    v=np.fromfile(root/f'{z.key[-1]}.private','c16').reshape(15,z.count)
    assert np.max(abs(v[0]-z.y[1]))<1e-11 and np.max(abs(v[1]-z.y[3]))<1e-11
    assert np.max(abs(v[0]-v[1]-v[2]))<1e-10
    return v[3:]

if __name__=='__main__':
    build()
    env={k:v for k,v in os.environ.items() if not k.endswith(('479','510','511','512'))}
    env.update(FADE479=str(target[1]),NOISE479=str(target[2]),SHADOW479='1')
    p=subprocess.run(['null512/probe',str(target[0]),'short','8','-75','-20','.5','-6',
                      '300','2700','single','0'],env=env,capture_output=True,text=True,check=True,timeout=180)
    ref,data=p.stdout.splitlines()
    a=data.split(' ')
    assert a[1:5]==['1','1','1','360'] and len(ref)==len(a[-1])==90
    assert (int(ref,16)^int(a[-1],16)).bit_count()==34
    for i in (4,5,6):print(i,nulls(Grid(target,i)).shape,flush=True)
