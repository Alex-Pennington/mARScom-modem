# SPDX-License-Identifier: GPL-3.0-or-later
"""Private synthetic replay, no change to the decoder decisions. Run after lag523.build."""
from pathlib import Path
import shutil
import subprocess
from order523 import target, change, run
from lag523 import work
from predictive_panel import jobs

root=Path('capture524')
panel=[4806902,4701004,4700083,4700096,4700182,4700202,4700784,4700985,4701030]


def build():
    root.mkdir(mode=0o700)
    for d in ('m110d','channel'):
        shutil.copytree(work/d,root/d)
    bench=change((work/'bench.cpp').read_text(),'inline std::FILE* grid_file;',
                 'inline std::FILE *grid_file,*pre_file;')
    (root/'bench.cpp').write_text(change(bench,'if(!grid_file)return 5;',r'''
    pre_file=std::fopen((std::string(argv[14])+".pre").c_str(),"wb");
    if(!grid_file || !pre_file)return 5;'''))
    h=root/'m110d/appd_rx.h'
    h.write_text(change(h.read_text(),'        return path_delay;',r'''
        if(path_delay){
            auto put=[](double x){if(std::fwrite(&x,sizeof x,1,pre_file)!=1)std::abort();};
            auto emit=[&](cplx z){put(z.real());put(z.imag());};
            put(recovery_frames_.size());put(fixed_chips_.size());put(sps_);
            put(fo_);put(rate_);put(path_delay);
            for(double x:profile)put(x);
            for(int k:fixed_chips_)emit(psk8(k));
            for(long sf:recovery_frames_){
                put(sf);
                for(int k=0;k<int(fixed_chips_.size())*sps_;++k)
                    emit(at(spos(sf+double(k)/sps_)));
            }
        }
        return path_delay;'''))
    subprocess.run(['g++','-std=c++17','-O2','-static','-ffp-contract=off',
                    '-pthread',f'-I{root}','-DM110D_WALSH_FING_THR=2.0',
                    root/'bench.cpp','-o',root/'probe'],check=True)


def capture(t,order):
    path=root/str(t[0])
    digest,row,events=run([*t[:-1],'1'],order,path,exe=root/'probe')
    path.unlink()
    path.with_suffix('.events').write_text('\n'.join(events)+'\n')
    print(t[0],digest[:16],t[8],sum(e.startswith('edit ') for e in events),flush=True)


if __name__=='__main__':
    build()
    old={t[0]:t for t in jobs()}
    capture(target,1)
    for seed in panel[1:]:
        capture(old[seed],0)
