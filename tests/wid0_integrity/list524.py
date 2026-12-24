# SPDX-License-Identifier: GPL-3.0-or-later
"""Shadow block 2 on the fixed channel. Compare stock list, refined union
and a waveform-driven list. Isolate quality bypass. No label in decisions."""
from pathlib import Path
import os
import subprocess
import shutil
import sys
from order523 import run, target, change

root=Path('list524')
extra=r'''
    if(block-in.start_sym==2*channels*kWalshLen){
        auto append=[&](const char* label,const auto& left,const auto& right){
            int nearest=40;
            walsh_visit_paths(left,right,code,[&](const auto& bits){
                auto w=pack(bits);
                nearest=std::min(nearest,__builtin_popcountll(w^ref524));
                if(seen524.insert(w).second)ranked.emplace_back(score(w),w);
            });
            std::fprintf(stderr,"%s %d %zu\n",label,nearest,ranked.size());
        };
        for(auto& p:ranked)seen524.insert(p.second);
        if(test524==1)append("refined",ref1,ref2);
        if(test524==2){
            // Independent two-column projection for each Walsh interval.
            // Use only the time common to both paths, without adjacent labels.
            double ll[80];
            int width=kWalshLen*in.sps;
            for(int i=0;i<channels;i++){
                double metric[4]{};
                for(int d=0;d<4;d++){
                    const auto& A=bank[i][d][0];
                    const auto& B=bank[i][d][1];
                    double aa=0,bb=0;
                    cplx ab{},az{},bz{};
                    int low=i*width+std::max(0,delay);
                    int high=(i+1)*width+std::min(0,delay);
                    for(int k=std::max(0,(low-first+stride-1)/stride);k<count && first+k*stride<high;k++){
                        auto u=A.samples.at(k-A.start),v=B.samples.at(k-B.start);
                        auto z=received[timing_radius][k];
                        aa+=std::norm(u);bb+=std::norm(v);ab+=std::conj(u)*v;
                        az+=std::conj(u)*z;bz+=std::conj(v)*z;
                    }
                    double det=aa*bb-std::norm(ab);
                    if(det>1e-12)metric[d]=(bb*std::norm(az)+aa*std::norm(bz)
                                    -2*std::real(std::conj(az)*ab*bz))/det;
                }
                ll[2*i]=std::max(metric[0],metric[1])-std::max(metric[2],metric[3]);
                ll[2*i+1]=std::max(metric[0],metric[2])-std::max(metric[1],metric[3]);
            }
            std::vector<double> left(40),right(40);
            for(int j=0;j<40;j++){
                left[j]=ll[(2*j*increment)%80];
                right[j]=ll[((2*j+1)*increment)%80];
            }
            append("wave",left,right);
        }
    }
'''


def build():
    source=Path('trace524')
    root.mkdir(mode=0o700)
    for d in ('m110d','channel'):
        shutil.copytree(source/d,root/d)
    bench='#include <set>\n'+(source/'bench.cpp').read_text()
    bench=change(bench,'inline int draw_order;','inline int draw_order,test524;')
    bench=change(bench,"use_predict=*arm=='1';","test524=*arm-'0'; use_predict=true;")
    (root/'bench.cpp').write_text(bench)
    h=root/'m110d/appd_walsh.h'
    s=change(h.read_text(),'inline std::vector<int> walsh_recover(','''
inline std::vector<double> ref1,ref2;
inline std::vector<int> walsh_recover(''')
    s=change(s,'if (!weak_block && bq < 0.32 && ip->input_bits == 40 && alt_wins) {',r'''
        if (!weak_block && (bq < 0.32 || pos-in.start_sym==3*nsym*kWalshLen)
             && ip->input_bits == 40 && alt_wins) {
            ref1=s1;ref2=s2;''')
    s=change(s,'    const uint64_t initial = pack(original);',
             '    std::set<uint64_t> seen524;\n'+extra+'\n    const uint64_t initial = pack(original);')
    h.write_text(s)
    subprocess.run(['g++','-std=c++17','-O2','-static','-ffp-contract=off',
                    '-pthread',f'-I{root}','-DM110D_WALSH_FING_THR=2.0',
                    root/'bench.cpp','-o',root/'probe'],check=True)


def audit(seed):
    os.environ['PAYLOAD524']=str(seed)
    path=root/str(seed)
    digest,(_,truth,arms),events=run([*target[:-1],'012'],1,path,exe=root/'probe')
    path.unlink()
    pieces='\n'.join(events).split('before ')[1:]
    assert len(pieces)==3
    for i,(p,data) in enumerate(zip(arms,pieces)):
        diff=bin(int(truth,16)^int(p[-1],16))[2:].zfill(136) if p[2] and p[3]==136 else None
        errors=[diff[j:j+40].count('1') for j in range(0,136,40)] if diff else None
        print(seed,digest[:16],i,errors,data.splitlines()[0],
              [line for line in data.splitlines() if line.startswith(('words','refined','wave','edit'))],flush=True)


if __name__=='__main__':
    if not root.exists():
        build()
    for seed in map(int,sys.argv[1:]):
        audit(seed)
