# SPDX-License-Identifier: GPL-3.0-or-later
"""Frozen screen. Retain existing trigger, shortlist, threshold, endpoint
fallback and four-fold spacing check. Add unique refined closed paths.
Use only synthetic private scratch. Run after pair524.build()."""
import os
from pathlib import Path
import shutil
import subprocess
import sys
from order523 import change, run, target, score
from pair524 import decision
from capture524 import panel,jobs
import fit524

pre=Path('union524-pre')
post=Path('union524-post')


def build(source,root,expand):
    root.mkdir(mode=0o700)
    for d in ('m110d','channel'):
        shutil.copytree(source/d,root/d)
    bench=change((source/'bench.cpp').read_text(),'    std::string payload;',r'''
    appe::Rng alternative(std::stoull(std::getenv("PAYLOAD524")),13);
    alternative.uniform();
    std::string payload;''')
    bench=change(bench,'32+int(rng.uniform()*95)','32+int(alternative.uniform()*95)')
    if expand:
        bench='#include <set>\ninline bool expand524;\n'+bench
        bench=change(bench,"use_predict=*arm=='2';","use_predict=*arm!='0'; expand524=*arm=='3';")
        h=root/'m110d/appd_walsh.h'
        s=change(h.read_text(),'inline std::vector<int> walsh_recover(','''
inline thread_local std::vector<double> ref1,ref2;
inline std::vector<int> walsh_recover(''')
        s=change(s,'// A corrupt first codeword can bias the decision-directed rescore.',
                 'if(expand524){ref1=s1;ref2=s2;}')
        s=change(s,'    const uint64_t initial = pack(original);',r'''
    if(expand524){
        std::set<uint64_t> seen;
        for(const auto& p:ranked)seen.insert(p.second);
        walsh_visit_paths(ref1,ref2,code,[&](const auto& bits){
            const auto w=pack(bits);
            if(seen.insert(w).second)ranked.emplace_back(score(w),w);
        });
    }
    const uint64_t initial = pack(original);''')
        h.write_text(s)
    (root/'bench.cpp').write_text(bench)
    subprocess.run(['g++','-std=c++17','-O2','-static','-ffp-contract=off',
                    '-pthread',f'-I{root}','-DM110D_WALSH_FING_THR=2.0',
                    root/'bench.cpp','-o',root/'probe'],check=True)


def check(t,order,payload):
    seed=t[0]
    os.environ['PAYLOAD524']=str(payload)
    path=pre/str(payload)
    digest,(_,truth,[p]),_=run([*t[:-1],'1'],order,path,exe=pre/'probe')
    delta=decision(payload) if path.with_suffix('.pre').stat().st_size else 0.
    os.environ['SHIFT524']=str(delta)
    hash2,(_,truth2,[a,q,u]),_=run([*t[:-1],'023'],order,path,True,exe=post/'probe')
    path.unlink()
    assert truth==truth2 and digest==hash2
    if not delta:
        assert p==q
    def endpoint(x):
        return x if x[2:4]==a[2:4] else a
    def errors(x):
        if x[2] and len(x[-1])==len(truth):
            return (int(x[-1],16)^int(truth,16)).bit_count()
        return None
    print(seed,payload,t[8],digest[:16],delta,
          *[score([t,truth,[a,b]]) for b in (p,q,u)],
          'errors',[errors(v) for v in (a,endpoint(p),endpoint(q),endpoint(u))],
          'changes',q[6:8],u[6:8],'different',int(q[-1]!=u[-1]),flush=True)


if __name__=='__main__':
    for source,root,expand in [(Path('capture524'),pre,False),(Path('pair524'),post,True)]:
        if not (root/'probe').exists():
            build(source,root,expand)
    fit524.root=pre
    if sys.argv[1]=='check':
        old={t[0]:t for t in jobs()}
        for seed in [4806902,5240203,5240205,5240204]:
            check(target,1,seed)
        for seed in panel[1:]:
            check(old[seed],0,seed)
    elif sys.argv[1]=='fresh':
        for seed in range(5240301,5240307):
            check(target,1,seed)
        for j,mode in enumerate(['dual','dual','single','single','null','null']):
            seed=5240401+j
            sign=1 if j%2==0 else -1
            check([seed,-3,75*sign,20*sign,2,0,450,2550,mode,'10'],1,seed)
    else:
        raise ValueError('check or fresh')
