# SPDX-License-Identifier: GPL-3.0-or-later
"""Freeze receiver observations at each block entry on the two bypass513
locks. No shadow decoder, list expansion, timing feedback or output edits."""
from auditshift510 import Path,sub,shutil,subprocess,os,fixture,np,Grid
from contextlib import chdir

root=Path("timing514")
pair=(5137003,5138004)
hook=r'''
        const int idx514=(pos-in.start_sym)/(40*kWalshLen);
        if(idx514>=7 && idx514<=9 && nsym==40 && in.sps==4){
            std::string name=std::string("timing514/private/")+std::getenv("NOISE479")+"-"+std::to_string(idx514);
            FILE* f=std::fopen(name.c_str(),"wbx");
            if(!f)std::abort();
            for(int k=0;k<2496;k++){
                auto get=[&](){return in.sample(pos+(17+k)*2/(in.sps*in.clock_ratio),tau);};
                auto a=get();
                use_clean=true;
                auto b=get();
                use_clean=false;
                double row[]={trace_n,a.real(),a.imag(),b.real(),b.imag()};
                if(std::fwrite(row,sizeof(double),5,f)!=5)std::abort();
            }
            if(std::fclose(f))std::abort();
            std::fprintf(stderr,"lock514 %d %.12f %.12f %.12f\n",idx514,tau,in.clock_ratio,wr);
        }
'''

def build():
    shutil.copytree('auditshift510',root,ignore=shutil.ignore_patterns('probe','b2','b4','check'))
    (root/'private').mkdir(mode=0o700)
    h=root/'m110d/appd_walsh.h'
    at='        const double recovery_timing = tau;'
    h.write_text(sub(h.read_text(),at,at+hook))
    subprocess.run(['g++','-O2','-std=c++17','-pthread','-Itiming514','-DM110D_WALSH_FING_THR=2.0',
                    'timing514/bench.cpp','-o','timing514/probe'],check=True)

def samples(n,i):
    t,a,b,c,d=np.fromfile(root/'private'/f'{n}-{i}',dtype='f8').reshape(2496,5).T
    assert np.max(abs(t-t[0]-2*np.arange(len(t))))<1e-9
    return t[0],a+1j*b,c+1j*d

def cached(n):
    with chdir('bypass513'):
        return Grid((5136108,5135113,n,3),8)

def capture(n,seed=5136108,fade=5135113,snr=3):
    env={k:v for k,v in os.environ.items() if not k.endswith(('479','510','511','512','513','514'))}
    env.update(FADE479=str(fade),NOISE479=str(n))
    def arm(probe):
        p=subprocess.run([probe,str(seed),'short',str(snr),'-75','-20','.5','-6','300','2700','single','0'],
                         env=env,capture_output=True,text=True,check=True,timeout=180)
        ref,data=p.stdout.splitlines()
        assert ref==fixture(seed)
        a=data.split(' ')
        print(n,[l for l in p.stderr.splitlines() if l.startswith(('read ','lock514 '))],flush=True)
        return a[1:9]+a[-1:]
    r=arm('timing514/probe')
    assert r==arm('auditshift510/probe')
    assert r[:4]==['1','1','1','360']
    err=(int(fixture(seed),16)^int(r[-1],16)).bit_count()
    if n in pair:
        z=cached(n)
        _,a,b=samples(n,8)
        assert np.max(abs(z.y[[1,3]]-[a,b]))<1e-10
        assert err==(19 if n==pair[0] else 26)
    print(n,err,[float(samples(n,i)[0]) for i in (7,8,9)],flush=True)

if __name__=='__main__':
    build()
    for n in pair:capture(n)
