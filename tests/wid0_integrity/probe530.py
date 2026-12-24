# SPDX-License-Identifier: GPL-3.0-or-later
"""Log both candidate banks for each real recovery and replay checked edits.
Build only in private scratch after prepare530.py."""
from pathlib import Path
import shutil
from prepare530 import compile_probe
from trace529 import root, change

dest = Path('probe530')


def build():
    dest.mkdir(mode=0o700)
    for folder in ('channel','m110d'):
        shutil.copytree(root/folder,dest/folder)
    src = (root/'bench.cpp').read_text()
    (dest/'bench.cpp').write_text('#include <cstdio>\ninline std::FILE* pre_file;\n'+src)
    # The grid logger also queries delay. Record the preamble just once.
    rx = Path('capture524/m110d/appd_rx.h').read_text()
    rx = change(rx, '        if(path_delay){', r'''
        if(path_delay && std::getenv("PRE530") && !pre_file){
            pre_file=std::fopen(std::getenv("PRE530"),"wbx");
            if(!pre_file)std::abort();''')
    (dest/'m110d/appd_rx.h').write_text(rx)
    h = dest/'m110d/appd_walsh.h'
    s = h.read_text()
    key = '    if(profile526){'
    s = change(s,key,r'''
    auto index530=std::to_string((block-in.start_sym)/(channels*kWalshLen));
    if(auto path=std::getenv("BANK530")){
        auto name=std::string(path)+(expand524?".wide.":".native.")+index530;
        auto fp=std::fopen(name.c_str(),"wbx");
        if(!fp)std::abort();
        auto put=[&](double x){if(std::fwrite(&x,sizeof x,1,fp)!=1)std::abort();};
        put(initial); put(score(initial)); put(best.second); put(best.first);
        for(auto& pair:ranked){put(pair.second);put(pair.first);}
        if(std::fclose(fp))std::abort();
        if(expand524)return original;
    }
    if(auto edit=std::getenv(("EDIT530_"+index530).c_str())){
        if(best.second==initial ||
           best.second!=std::stoull(std::getenv(("OLD530_"+index530).c_str())))std::abort();
        uint64_t w=std::stoull(edit);
        std::vector<int> result(channels);
        for(int i=0;i<channels;i++)result[i]=(w>>i)&1;
        std::fprintf(stderr,"edit530 %s\n",index530.c_str());
        return result;
    }
''' + key)
    s = change(s,'if(expand524){ref1=s1;ref2=s2;}',
               'if(std::getenv("BANK530")){ref1=s1;ref2=s2;}')
    key = '            if (recovery_delay)\n                refined = walsh_recover'
    s = change(s,key,r'''
            if(recovery_delay && std::getenv("BANK530")){
                expand524=true;
                auto copy=walsh_recover(in,pos-nsym*kWalshLen,recovery_timing,
                                        recovery_delay,s1,s2,code,refined,ip->increment);
                expand524=false;
                if(copy!=refined)std::abort();
            }
''' + key)
    h.write_text(s)
    compile_probe(dest)


if __name__ == '__main__':
    build()
