# SPDX-License-Identifier: GPL-3.0-or-later
"""Audit block 2 on the conditional replays. Truth read for logging only."""
import os
from pathlib import Path
import shutil
import subprocess
from order523 import target, run, change
import fit524
from fit524 import read,edits
from pair524 import decision

root=Path('trace524')


def build():
    source=Path('payload524-a')
    root.mkdir(mode=0o700)
    for d in ('m110d','channel'):
        shutil.copytree(source/d,root/d)
    s=change((source/'bench.cpp').read_text(),'inline int draw_order;',
             'inline int draw_order; inline unsigned long long ref524;')
    s=change(s,'    const auto& p = *interleaver_params(wid, kLongInterleaver);',r'''
    for(int j=0;j<40;j++)ref524|=static_cast<unsigned long long>(bits[80+(j+6)%40])<<j;
    const auto& p = *interleaver_params(wid, kLongInterleaver);''')
    (root/'bench.cpp').write_text(s)
    h=root/'m110d/appd_walsh.h'
    s=change(h.read_text(),'        if (!weak_block && bq < 0.32 && ip->input_bits == 40 && alt_wins) {',r'''
        if(pos-in.start_sym==3*nsym*kWalshLen){
            auto errs=[](const auto& vv){
                int e=0;
                for(int j=0;j<40;j++)e+=vv[j]!=int((ref524>>j)&1);
                return e;
            };
            std::fprintf(stderr,"before %d %d %.7f %d %d\n",errs(v),errs(refined),bq,alt_wins,int(weak_block));
        }
        if (!weak_block && bq < 0.32 && ip->input_bits == 40 && alt_wins) {''')
    s=change(s,'    if(best.second!=initial){',r'''
    if(block-in.start_sym==2*channels*kWalshLen){
        int nearest=40,top=40,rank=0,idx=0;
        for(const auto& item:ranked){
            int e=__builtin_popcountll(item.second^ref524);
            nearest=std::min(nearest,e);
            if(++idx<=shortlist)top=std::min(top,e);
            if(!e&&!rank)rank=idx;
        }
        std::fprintf(stderr,"words %d %d %d %d %d\n",nearest,top,rank,
            __builtin_popcountll(initial^ref524),__builtin_popcountll(best.second^ref524));
        for(int lag=delay-1;lag<=delay+1;lag++){
            fill(lag);
            double a0=score(ref524),a1=score(initial),a2=score(best.second);
            double b0=predict(ref524,0),b1=predict(initial,0),b2=predict(best.second,0);
            std::fprintf(stderr,"reference %d %.8f %.8f %.8f %.8f\n",
                         lag,a0-a1,a0-a2,b0-b1,b0-b2);
        }
        fill(delay);
    }
    if(best.second!=initial){''')
    h.write_text(s)
    subprocess.run(['g++','-std=c++17','-O2','-static','-ffp-contract=off',
                    '-pthread',f'-I{root}','-DM110D_WALSH_FING_THR=2.0',
                    root/'bench.cpp','-o',root/'probe'],check=True)


if __name__=='__main__':
    if not root.exists():
        build()
    fit524.root=root
    for seed in [4806902,*range(5240202,5240206)]:
        os.environ['PAYLOAD524']=str(seed)
        path=root/str(seed)
        digest,(_,truth,[p]),events=run([*target[:-1],'1'],1,path,exe=root/'probe')
        path.unlink()
        path.with_suffix('.events').write_text('\n'.join(events)+'\n')
        print(seed,digest[:16],'decoded errors by 40 bits',
              [sum(x!=y for x,y in zip(bin(int(truth,16))[2:].zfill(136)[j:j+40],
               bin(int(p[-1],16))[2:].zfill(136)[j:j+40])) for j in range(0,136,40)],flush=True)
        for line in events:
            if line.startswith(('before','words','reference','edit')):
                print(line)
        if p[6]:
            delta=decision(seed)
            for sym,gap,_ in edits(seed,read(seed)[0]):
                print(sym,'shift',delta,'gap',round(gap(delta),8))
