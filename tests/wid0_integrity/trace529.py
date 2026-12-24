# SPDX-License-Identifier: GPL-3.0-or-later
"""Private WID 0 SHORT traces. Separate first, refined and recovered bits.
Use the native template and sample builders at the original block timing."""
from pathlib import Path
import json
import os
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
from hashlib import sha256
import numpy as np
from edges528 import powers
from rescue528 import dest as source, setup, change, run, weight, unpack, cases

root = Path('trace529')
marker = unpack('4b65a5b2')
names = ['stock','pooled','early','late']


def build():
    root.mkdir(mode=0o700)
    for d in ('channel','m110d'):
        shutil.copytree(source/d,root/d)
    shutil.copyfile(source/'bench.cpp',root/'bench.cpp')
    header = root/'m110d/appd_walsh.h'
    s = header.read_text()
    # Reuse only construction of the grid, leaving the decoder intact.
    start = s.index('    const int timing_radius',s.index('inline std::vector<int> walsh_recover'))
    stop = s.index('    // Compare normalized residuals',start)
    grid = s[start:stop].replace('return original;', 'std::abort();')
    key = 'inline void decode_walsh('
    s = change(s,key,r'''
inline void grid529(const WalshInput& in,long block,double timing,
                    const std::vector<int>& v,const std::vector<int>& middle,
                    const std::vector<int>& last,double quality,int alt) {
    constexpr int channels=40;
    int delay=in.path_delay();
''' + grid + r'''
    long index=(block-in.start_sym)/(40*kWalshLen);
    auto file=std::string(std::getenv("TRACE529"))+"."+std::to_string(index);
    auto fp=std::fopen(file.c_str(),"wbx");
    if(!fp)std::abort();
    auto put=[&](double x){if(std::fwrite(&x,sizeof x,1,fp)!=1)std::abort();};
    auto vector=[&](const auto& a){for(auto x:a){put(x.real());put(x.imag());}};
    put(index);put(delay);put(first/stride);put(guard/stride);put(count);put(quality);put(alt);
    for(auto w:{&v,&middle,&last})
        for(int i=0;i<40;i++)put(w->at((i+34)%40));
    for(auto& y:received)vector(y);
    for(auto& interval:bank)for(auto& digit:interval)for(auto& part:digit){
        put(part.start);put(part.samples.size());vector(part.samples);
    }
    if(std::fclose(fp))std::abort();
}

''' + key)
    key = '        // Deep fades can leave a valid Short block boundary'
    s = change(s,key,'        const auto middle529=refined;\n'+key)
    key = '        if (weak_block && v != refined) break;'
    s = change(s,key,r'''
        if(ip->input_bits==40 && std::getenv("TRACE529"))
            grid529(in,pos-nsym*kWalshLen,recovery_timing,v,middle529,refined,bq,alt_wins);
''' + key)
    header.write_text(s)
    subprocess.run(['g++','-std=c++17','-O2','-static','-ffp-contract=off','-pthread',
                    f'-I{root}','-DM110D_WALSH_FING_THR=2.0',root/'bench.cpp','-o',root/'probe'],check=True)


def targets():
    yield *setup(4700096),4700096,4700096
    yield *setup(4700096),5282803,5282903
    yield *setup(4710427),4710427,4710427
    yield next(cases('check'))


def capture(t,order,seed,noise):
    path = root/str(seed)
    path.mkdir(mode=0o700)
    t = [*t[:-1],'0']
    os.environ.update(PAYLOAD524=str(seed),NOISE526=str(noise),SHIFT524='0')
    rows = []
    with TemporaryDirectory() as tmp:
        audio = Path(tmp)/'audio'
        os.environ['TRACE529'] = str(path/'stock')
        sha,(_,label,[stock]),_ = run(t,order,audio,exe=root/'probe')
        rows.append(stock)
        x = np.fromfile(audio,dtype=np.float64)
        if all(stock[:2]) and not stock[2]:
            for name,power in zip(names[1:],powers(x)):
                os.environ['TRACE529'] = str(path/name)
                y = weight(x,power)
                y.tofile(audio)
                digest,(_,_,[out]),_ = run(t,order,audio,True,root/'probe')
                assert sha256(y.tobytes()).hexdigest()==digest
                rows.append(out)
    os.environ.pop('TRACE529')
    # Keep expected bytes separate from receiver data.
    (path/'reference').write_text(label)
    (path/'receiver').write_text(json.dumps([t,order,noise,sha,rows]))
    print('captured',seed,sha[:16],[a[3] for a in rows],flush=True)


if __name__=='__main__':
    if not (root/'probe').exists():
        build()
    if sys.argv[1]=='check':
        for args in targets():
            capture(*args)
    else:
        assert sys.argv[1]=='build'
