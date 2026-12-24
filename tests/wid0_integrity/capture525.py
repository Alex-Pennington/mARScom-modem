# SPDX-License-Identifier: GPL-3.0-or-later
"""Synthetic private trace of the three union524 arms. Run in private scratch.
Only the logger sees the transmitted bits. No change to the decision path."""
from pathlib import Path
import os
import shutil
import subprocess
import sys
import numpy as np
from union524 import post, pre, change, run, jobs, target, decision, fit524

root=Path('capture525')
original=4701030
focus=[original,5240502,5240504,5240506]
known={t[0]:t for t in jobs()}

logger=r'''
    {
        int index=(block-in.start_sym)/(channels*kWalshLen);
        if(block-in.start_sym!=index*channels*kWalshLen)std::abort();
        std::string prefix=std::string(std::getenv("OUT525"))+"."+std::to_string(index);
        auto f=std::fopen((prefix+"."+arm525).c_str(),"wb");
        if(!f)std::abort();
        auto put=[&](double v){if(std::fwrite(&v,sizeof v,1,f)!=1)std::abort();};
        auto vec=[&](const auto& v){for(auto z:v){put(z.real());put(z.imag());}};
        put(block);put(index);put(count);put(first/stride);put(guard/stride);
        put(step);put(increment);put(delay);put(initial);put(best.second);put(best.first);
        for(int j=0;j<shortlist;j++)put(ranked[j].second);
        if(expand524){
            uint64_t reference=0;
            if(index>=0 && 40*(index+1)<=int(labels525.size())){
                for(int j=0;j<40;j++)reference|=uint64_t(labels525.at(40*index+(j+6)%40))<<j;
                put(reference);
            }else put(-1);
            for(const auto* ll:{&s1,&s2,(const std::vector<double>*)&ref1,(const std::vector<double>*)&ref2})
                for(double x:*ll)put(x);
            for(auto& v:received)vec(v);
            for(auto& group:bank)for(auto& digit:group)for(auto& part:digit){
                put(part.start);put(part.samples.size());vec(part.samples);
            }
            put(ranked.size());
            for(auto& item:ranked){put(item.second);put(item.first);}
        }
        if(std::fclose(f))std::abort();
    }
'''


def build():
    root.mkdir(mode=0o700,exist_ok=True)
    for d in ('m110d','channel'):
        shutil.copytree(post/d,root/d)
    src='#include <vector>\ninline std::vector<int> labels525;\ninline char arm525;\n'
    src+=change((post/'bench.cpp').read_text(),'    const auto code = ConvCode::make(false);',
                '    labels525=bits;\n    const auto code = ConvCode::make(false);')
    src=change(src,"use_predict=*arm!='0';","arm525=*arm; use_predict=*arm!='0';")
    (root/'bench.cpp').write_text(src)
    h=root/'m110d/appd_walsh.h'
    h.write_text(change(h.read_text(),'    if(best.second!=initial){',logger+'    if(best.second!=initial){'))
    subprocess.run(['g++','-std=c++17','-O2','-static','-ffp-contract=off',
                    '-pthread',f'-I{root}','-DM110D_WALSH_FING_THR=2.0',
                    root/'bench.cpp','-o',root/'probe'],check=True)


def setup(seed):
    if seed in focus or seed in (5250107,5250108,5250109):
        return known[original],0
    if 5250101<=seed<=5250106:
        return known[original if seed%2 else 4700985],0
    if seed in (5240501,5240503,5240505,5250110,5250111,5250112):
        return setup(4710365)
    if seed==4806902:
        return target,1
    if 4710001<=seed<=4711116:
        return [seed,*known[seed-10000][1:]],0
    return known[seed],0


def capture(seed):
    t,order=setup(seed)
    path=root/str(seed)
    os.environ.update(PAYLOAD524=str(seed),OUT525=str(path))
    fit524.root=pre
    recorded=pre/f'{seed}.pre'
    if not recorded.exists():
        run([*t[:-1],'1'],order,pre/str(seed),exe=pre/'probe')
        (pre/str(seed)).unlink()
    shift=decision(seed) if recorded.stat().st_size else 0
    os.environ['SHIFT524']=str(shift)
    digest,(_,truth,arms),events=run([*t[:-1],'023'],order,path,exe=root/'probe')
    path.unlink()
    bits=np.unpackbits(np.frombuffer(bytes.fromhex(truth),dtype='u1'))
    def errors(a):
        if not a[2] or a[3]!=len(bits) or len(a[-1])!=len(truth):
            return None
        diff=bits^np.unpackbits(np.frombuffer(bytes.fromhex(a[-1]),dtype='u1'))
        return [int(diff[i:i+40].sum()) for i in range(0,len(bits),40)]
    print(seed,digest[:16],len(bits),shift,[errors(a) for a in arms],events,flush=True)
    for f in sorted(root.glob(f'{seed}.*.3')):
        v=np.fromfile(f)
        assert v[1]==int(f.name.split('.')[1])
        print('block',int(v[1]),'symbol',int(v[0]),'delay',int(v[7]),'distances',
              [(int(w)^int(v[19])).bit_count() for w in [v[8],np.fromfile(f.with_suffix('.0'))[9],v[9]]],
              flush=True)


if __name__=='__main__':
    if not (root/'probe').exists():
        build()
    for seed in list(map(int,sys.argv[1:])) or focus:
        capture(seed)
