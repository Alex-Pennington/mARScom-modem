# SPDX-License-Identifier: GPL-3.0-or-later
"""Freeze before new seeds. Compare stock with agreement protecting only a
completed EOM. Need two distinct fresh exact gains, no exact loss, new
wrong, null accept or lost correct word. No promotion on this screen."""
from pass_replay import Path, shutil, sub, subprocess, score, fixture
from concurrent.futures import ThreadPoolExecutor
from collections import Counter
import json

root=Path('marker-pass')
def build():
    shutil.copytree('predictive',root)
    h=root/'m110d/appd_walsh.h'
    s=sub(h.read_text(),'if (recovery_delay)',r'''bool protect=false;
            if(recovery_delay && v==refined){
                auto tmp=outbits;
                tmp.insert(tmp.end(),pending.begin(),pending.end());
                for(int i=0;i<40;i++)tmp.push_back(v[(i+34)%40]);
                RxResult probe{};
                protect=walsh_find_eom(tmp,probe);
                std::fprintf(stderr,"AG %d\n",int(protect));
            }
            if (recovery_delay && !protect)''')
    h.write_text(s)
    subprocess.run(['g++','-O2','-std=c++17','-pthread','-Imarker-pass',
                    '-DM110D_WALSH_FING_THR=2.0',str(root/'bench.cpp'),'-o',str(root/'check')],check=True)

def trial(t):
    arms=[]
    for exe in ['predictive/check','marker-pass/check']:
        r=subprocess.run([exe,str(t[0]),'short',*map(str,t[1:]),'0'],
                         capture_output=True,text=True,check=True,timeout=180)
        ref,line=r.stdout.splitlines()
        assert ref==fixture(t[0])
        *f,data=line.split(' ')
        arms.append([*map(int,f[1:]),data])
    risk=r.stderr.splitlines().count('AG 1')
    if not risk:assert arms[0][:8]==arms[1][:8] and arms[0][-1]==arms[1][-1]
    return t,score([t,ref,arms])[:2],risk,r.stderr.splitlines().count('AG 0'),[a[3] for a in arms]

def fresh():
    # Enrich for payloads whose last block contains the complete marker.
    # Select by length alone, never by decode. Matched controls per seed.
    seeds=[s for s in range(4740001,4740101) if len(fixture(s))*4%40<=8][:8]
    assert len(seeds)==8
    for j,s in enumerate(seeds):
        k=(-1)**j
        for m,n in [('dual',-3),('dual',8),('single',-3),('null',-3)]:
            yield [s,n,k*75,k*20,[0.5,1][(j//2)%2],6,300,2700,m]

if __name__=='__main__':
    build()
    dev=[[4700096,-3,-75,-20,0.5,6,300,2700,'dual'],
         [4700695,-3,75,20,1,-6,300,2350,'dual'],
         [4710427, -3,75,20,1,0,450,2550,'dual'],
         [4700083,-3,75,20,0.5,6,300,2700,'dual']]
    with ThreadPoolExecutor(5) as pool:
        for r in pool.map(trial,dev):print(r,flush=True)
        with open('pass474.jsonl','x') as f:
            for row in pool.map(trial,fresh()):print(json.dumps(row),file=f,flush=True)
    rows=list(map(json.loads,open('pass474.jsonl')))
    print(Counter((t[8],t[1],l) for t,l,*_ in rows))
    print('triggers',sum(r[2] for r in rows),'other agreements',sum(r[3] for r in rows))
