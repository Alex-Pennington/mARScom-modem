# SPDX-License-Identifier: GPL-3.0-or-later
"""SHORT synthetic diagnostic. Ground truth used only after ranking for audit."""
import json, os, shutil, subprocess
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from pass_control import cases, trial, fixture, score
from predictive_panel import sub

def build(root):
    shutil.copytree('predictive',root)
    h=root/'m110d/appd_walsh.h'
    b=root/'bench.cpp'
    b.write_text(sub(b.read_text(),'const auto code = ConvCode::make(false);',
                     'audit_bits=bits; const auto code = ConvCode::make(false);'))
    s=sub(h.read_text(),'inline std::vector<int> walsh_recover(','''inline std::vector<int> audit_bits;
inline std::vector<int> walsh_recover(''')
    s=sub(s,'    auto predict=[&]',r'''    if(use_predict){
        int i=(block-in.start_sym)/(channels*kWalshLen);
        uint64_t ref=0;
        for(int j=0;j<40;j++)ref|=uint64_t(audit_bits.at(i*40+(j+6)%40))<<j;
        int rank=0,near=40,top=40;
        for(int k=0;k<(int)ranked.size();k++){
            int d=__builtin_popcountll(ref^ranked[k].second);
            if(!d&&!rank)rank=k+1;
            near=std::min(near,d);
            if(k<8)top=std::min(top,d);
        }
        std::fprintf(stderr,"SEARCH %d delay %d rank %d/%zu near %d top8 %d initial %d winner %d scores %.8f %.8f %.8f\n",
            i,delay,rank,ranked.size(),near,top,__builtin_popcountll(initial^ref),
            __builtin_popcountll(best.second^ref),score(initial),best.first,score(ref));
    }
    auto predict=[&]''')
    s=sub(s,'if(cv<=0){',r'''std::fprintf(stderr,"CV %.8f\n",cv);
            if(cv<=0){''')
    s=sub(s,'int alt_wins = 0;', 'int alt_wins = 0; double alt_margin=0;')
    s=sub(s,'alt_wins = aa > an;', 'alt_margin=aa-an; alt_wins = aa > an;')
    s=sub(s,'if (!weak_block && bq < 0.32 && ip->input_bits == 40 && alt_wins) {',r'''int idx=(pos-in.start_sym)/(nsym*kWalshLen)-1;
        if(use_predict && idx>=3 && idx<=5)
            std::fprintf(stderr,"BLOCK %d quality %.7f alt %d margin %.7f\n",idx,bq,alt_wins,alt_margin);
        if (!weak_block && bq < 0.32 && ip->input_bits == 40 && (alt_wins || std::getenv("OPEN_ALT"))) {''')
    s=sub(s,'// Seed the candidate list', '''audit_s1=s1; audit_s2=s2;
            // Seed the candidate list''')
    s=sub(s,'inline std::vector<int> audit_bits;', '''inline thread_local std::vector<double> audit_s1,audit_s2;
inline std::vector<int> audit_bits;''')
    s=sub(s,'    if(best.second!=initial){',r'''    if(use_predict){
        int i=(block-in.start_sym)/(channels*kWalshLen);
        uint64_t ref=0;
        for(int j=0;j<40;j++)ref|=uint64_t(audit_bits.at(i*40+(j+6)%40))<<j;
        auto coverage=[&](auto& x,auto& z){
            int n=0,d=40,hits=0;
            walsh_visit_paths(x,z,code,[&](const auto& bits){
                int e=__builtin_popcountll(pack(bits)^ref);
                d=std::min(d,e);hits+=e==0;n++;
            });
            std::fprintf(stderr," paths=%d nearest=%d hits=%d",n,d,hits);
        };
        std::fprintf(stderr,"AUDIT %d first",i);
        coverage(s1,s2);
        std::fprintf(stderr," refined");
        coverage(audit_s1,audit_s2);
        if(i>=3 && i<=5){
            std::pair<double,uint64_t> a={score(initial),initial},b={predict(initial),initial};
            int ahead=0,above=0;
            double rs=score(ref),rp=predict(ref);
            walsh_visit_paths(audit_s1,audit_s2,code,[&](const auto& bits){
                auto w=pack(bits);
                double u=score(w),v=predict(w);
                a=std::max(a,std::make_pair(u,w));
                b=std::max(b,std::make_pair(v,w));
                ahead+=u>rs; above+=v>rp;
            });
            std::fprintf(stderr," higher=%d/%d winner_errors=%d/%d",ahead,above,
                __builtin_popcountll(a.second^ref),__builtin_popcountll(b.second^ref));
        }
        std::fprintf(stderr," heldout(ref,winner,initial) %.9f %.9f %.9f\n",
                     predict(ref),predict(best.second),predict(initial));
    }
    if(best.second!=initial){''')
    h.write_text(s)
    subprocess.run(['g++','-O2','-std=c++17','-pthread','-I'+str(root),'-DM110D_WALSH_FING_THR=2.0',
                    str(b),'-o',str(root/'probe')],check=True)

def run(exe,t,relax=False):
    env=os.environ.copy()
    env.pop('OPEN_ALT',None)
    if relax: env['OPEN_ALT']='1'
    p=subprocess.run([str(exe),str(t[0]),'short',*map(str,t[1:])],env=env,check=True,
                     capture_output=True,text=True,timeout=180)
    ref,*lines=p.stdout.splitlines()
    assert ref==fixture(t[0])
    pair=[]
    for l in lines:
        *meta,data=l.split(' ')
        pair.append([*map(int,meta[1:]),data])
    assert len(pair)==2
    if exe.name=='probe':print(p.stderr.strip())
    for arm in pair:
        assert arm[3]==len(ref)*4 and len(arm[-1])==len(ref)
        print('end',arm[3],'errors',[(int(ref[i:i+10],16)^int(arm[-1][i:i+10],16)).bit_count()
                                      for i in range(0,len(ref),10)])
    return score([t,ref,pair]),[a[:8]+a[-1:] for a in pair]

if __name__=='__main__':
    t=next(t for t in cases() if t[0]==4730005 and t[1]==-3 and t[8]=='dual')
    f=Path('pass473.jsonl')
    assert sha256(f.read_bytes()).hexdigest()=='6b8d6643d653c14b41625790e52d071a847947251aa76995608007572bb46ac9'
    assert trial(t)==next(r for r in map(json.loads,f.read_text().splitlines()) if r[0]==t)
    base=run(Path('predictive/check'),t)
    with TemporaryDirectory() as d:
        root=Path(d)/'diag'
        build(root)
        assert run(root/'probe',t)==base
        print('normal',base[0])
        print('open',run(root/'probe',t,True)[0])
