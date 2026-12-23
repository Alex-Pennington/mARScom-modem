# SPDX-License-Identifier: GPL-3.0-or-later
"""Frozen exploratory check of four-symbol local gain radius after one478.
Arm 0 stock, 1 direct-only on measured zero delay when normal SHORT recovery
would otherwise run. No change to endpoint handling. Reject on any clean
in-range word damage, exact loss, newly wrong, or null accept. Never promote
on a development repair alone. Separate shadow checks never edit output."""
from one478 import Path,shutil,subprocess,sub,fixture,score,json,ThreadPoolExecutor

def build():
    root=Path('four479')
    shutil.copytree('one478',root)
    h=root/'m110d/appd_walsh.h'
    s=h.read_text()
    # Keep the same stock recovery when a delay is measured.
    i=s.index('        auto ordinary=best;')
    j=s.index('    if(best.second!=initial)',i)
    s=s[:i]+r'''        if(!delay){
            best={predict(initial,4),initial};
            int count_paths=0;
            for(auto item:ranked){
                auto w=item.second;
                double p=predict(w,4);
                if(p>best.first)best={p,w};
                ++count_paths;
            }
            // The benchmark supplies labels only to this audit after selection.
            int idx=(block-in.start_sym)/(channels*kWalshLen);
            if(idx>=0 && size_t((idx+1)*40)<=audit_bits.size()){
                uint64_t ref=0;
                for(int k=0;k<40;k++)ref|=uint64_t(audit_bits.at(idx*40+(k+6)%40))<<k;
                std::fprintf(stderr,"check %d %d %d %d %.9f\n",idx,count_paths-1,
                    __builtin_popcountll(initial^ref),__builtin_popcountll(best.second^ref),
                    best.first-predict(initial,4));
            }else std::fprintf(stderr,"outside\n");
        }
    }
'''+s[j:]
    # Forced diagnostics on an additional selected +8 dB case, never used in the panel.
    s=sub(s,'        // Deep fades can leave',r'''        if(use_predict && std::getenv("SHADOW479") && ip->input_bits==40 && !weak_block){
            (void)walsh_recover(in,pos-nsym*kWalshLen,recovery_timing,0,s1,s2,code,refined,ip->increment);
        }
        // Deep fades can leave''')
    h.write_text(s)
    subprocess.run(['g++','-O2','-std=c++17','-pthread','-Ifour479','-DM110D_WALSH_FING_THR=2.0',
                    'four479/bench.cpp','-o','four479/probe'],check=True)

def trial(t,shadow=False):
    import os
    env=os.environ.copy()
    env.pop('SHADOW479',None)
    if shadow:env['SHADOW479']='1'
    p=subprocess.run(['four479/probe',str(t[0]),'short',*map(str,t[1:])],env=env,
                     capture_output=True,text=True,check=True,timeout=240)
    ref,*lines=p.stdout.splitlines()
    assert ref==fixture(t[0]) and ''.join(x[0] for x in lines)==t[-1]
    arms=[]
    for x in sorted(lines):
        *f,data=x.split(' ')
        arms.append([*map(int,f[1:]),data])
    checks=[list(map(json.loads,l.split()[1:])) for l in p.stderr.splitlines()
            if l.startswith('check ') and t[8]!='null']
    assert all(c[1]==1536 for c in checks)
    return dict(t=t,out=score([t,ref,arms])[:2],checks=checks,shadow=shadow,
                outside=p.stderr.count('outside'),cpu=[x[8] for x in arms],
                end=[x[3] for x in arms],diff=arms[0][-1]!=arms[1][-1])

def development():
    print(json.dumps(trial([4760002,-3,-75,-20,1,6,300,2700,'single','01'])),flush=True)
    print(json.dumps(trial([4760002,8,-75,-20,1,6,300,2700,'dual','10'],True)),flush=True)

def fresh():
    # Trigger enrichment by payload length only. No scoring or channel screening.
    seeds=[n for n in range(4790001,4790101) if len(fixture(n))>=80][:8]
    assert len(seeds)==8
    rows=[[seed,n,k*75,k*20,[.5,1,2][j%3],[-6,6,0][j%3],300,2700,m,
           '01' if j%4 in (0,3) else '10']
          for j,seed in enumerate(seeds) for k in [(-1)**j]
          for m,n in [('single',-3),('single',-1),('dual',-3),('dual',8),('null',-3)]]
    with ThreadPoolExecutor(4) as pool:
        for row in pool.map(trial,rows):print(json.dumps(row),flush=True)
if __name__=='__main__':
    build()
    development()
    fresh()
