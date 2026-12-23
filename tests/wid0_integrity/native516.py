# SPDX-License-Identifier: GPL-3.0-or-later
"""Private capture of both WID 0 soft decisions and their RAKE inputs.
Save native baseband only on the two matched synthetic traces."""
from trace515 import Path,sub,shutil,subprocess,os,fixture,np,load,history,controls
from compare515 import previous,digits
from miss515 import first,last

root=Path('native516')
other=(5152585,5151157,5156006,3,6,7)
gain=(5142094,5141021,5143002,3,8,8)
cases=[(last,7),(other,7),(first,6),(last,6),(gain,8),
       *((t,t[4]) for t in history+controls)]

def cached(t,i):
    return previous(t[2]) if t==gain else load(t,i)

def build():
    shutil.copytree('auditshift510',root,ignore=shutil.ignore_patterns('probe','b2','b4','check'))
    (root/'private').mkdir(mode=0o700)
    rx=root/'m110d/appd_rx.h'
    at='        r.data_start_sample = spos((double)data_start_sym_);'
    rx.write_text(sub(rx.read_text(),at,at+r'''
        if(std::getenv("BASE516")){
            FILE* f=std::fopen("base","wbx");
            if(!f || std::fwrite(&fo_,sizeof(double),1,f)!=1)std::abort();
            for(const auto* a:{&y_,&clean_bb})
                if(std::fwrite(a->data(),sizeof(cplx),a->size(),f)!=a->size())std::abort();
            if(std::fclose(f))std::abort();
        }
'''))
    h=root/'m110d/appd_walsh.h'
    at='        if(std::getenv("SHADOW479") && ip->input_bits==40 && !weak_block){'
    h.write_text(sub(h.read_text(),at,r'''
        if(ip->input_bits==40 && std::getenv("OUT516")){
            int idx=(pos-in.start_sym)/(40*kWalshLen)-1;
            std::string name="block-"+std::to_string(idx);
            FILE* f=std::fopen(name.c_str(),"wbx");
            if(!f)std::abort();
            auto emit=[&](const auto& a){
                if(std::fwrite(a.data(),sizeof(a[0]),a.size(),f)!=a.size())std::abort();
            };
            emit(v);emit(refined);emit(blk);emit(rescored);
            for(auto& a:corr)emit(a);
            for(auto& a:used)emit(a);
            if(std::fclose(f))std::abort();
        }
'''+at))
    subprocess.run(['g++','-O2','-std=c++17','-pthread','-Inative516',
                    '-DM110D_WALSH_FING_THR=2.0','native516/bench.cpp','-o','native516/probe'],check=True)

def folder(t):
    return root/'private'/'-'.join(map(str,t[:4]))

def read(t,i):
    with (folder(t)/f'block-{i}').open('rb') as f:
        bits=np.fromfile(f,'i4',80).reshape(2,40)
        soft=np.fromfile(f,'f8',160).reshape(2,80)
        corr=np.fromfile(f,'c16',40*15*4).reshape(40,15,4)
        used=np.fromfile(f,'?',600).reshape(40,15)
        assert not f.read() and np.all(used[:,7])
    return bits,soft,corr,used

def capture(t):
    seed,fade,n,snr=t[:4]
    dest=folder(t)
    dest.mkdir(mode=0o700)
    env={k:v for k,v in os.environ.items() if not k.endswith(('479','510','511','512','513','514','515','516'))}
    env.update(FADE479=str(fade),NOISE479=str(n),OUT516='1')
    if t in (last,other):env['BASE516']='1'
    p=subprocess.run([(root/'probe').resolve(),str(seed),'short',str(snr),'-75','-20','.5','-6',
                      '300','2700','single','0'],cwd=dest,env=env,capture_output=True,text=True,check=True,timeout=180)
    ref,data=p.stdout.splitlines()
    a=data.split(' ')
    assert ref==fixture(seed) and a[1:5]==['1','1','1','360'] and len(a[-1])==90
    for tt,i in cases:
        if tt!=t:continue
        z,_=cached(t,i)
        b,*_=read(t,i)
        assert np.array_equal(digits(b)[1],z.d[z.ini])
        assert np.packbits(np.roll(b[1],6)).tobytes().hex()==a[-1][10*i:10*i+10]
        print(seed,n,i,'pass distance',int((b[0]!=b[1]).sum()),flush=True)

if __name__=='__main__':
    build()
    for t in dict.fromkeys(t for t,_ in cases):capture(t)
