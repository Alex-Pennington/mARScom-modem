# SPDX-License-Identifier: GPL-3.0-or-later
"""Bounded synthetic screen. Arm 0 stock, arm 1 changes only failed boundary cases.
Reject on any exact loss, new wrong or null accept. No efficacy inference."""
from pathlib import Path
import shutil, subprocess,json
from concurrent.futures import ThreadPoolExecutor
from predictive_panel import sub
from pool_worker import score
from payload_audit import fixture

def build(root):
    shutil.copytree('predictive',root)
    h=root/'m110d/appd_walsh.h'
    s=sub(h.read_text(),'inline std::vector<int> walsh_recover(','''inline thread_local bool extra=false;
inline std::vector<int> walsh_recover(''')
    s=sub(s,'if (!weak_block && bq < 0.32 && ip->input_bits == 40 && alt_wins) {',
          '''extra=use_predict && !alt_wins;
        if (!weak_block && bq < 0.32 && ip->input_bits == 40 && (alt_wins || extra)) {''')
    s=sub(s,'// Seed the candidate list with the original observations.',
          'if(!extra){')
    s=sub(s,'if (!recovery_delay_measured) {','} if (!recovery_delay_measured) {')
    s=sub(s,'if(use_predict){','if(false){')
    s=sub(s,'    if(best.second!=initial){',r'''    if(extra){
        double floor=score(initial);
        best={predict(initial),initial};
        for(auto item:ranked)if(item.first>floor){
            double p=predict(item.second);
            if(p>best.first)best={p,item.second};
        }
        std::fprintf(stderr,"extra %d\n",int(best.second!=initial));
    }
    if(best.second!=initial){''')
    h.write_text(s)
    subprocess.run(['g++','-O2','-std=c++17','-pthread','-I'+str(root),'-DM110D_WALSH_FING_THR=2.0',str(root/'bench.cpp'),'-o',str(root/'test')],check=True)

def trial(t):
    p=subprocess.run(['refined475/test',str(t[0]),'short',*map(str,t[1:])],capture_output=True,text=True,check=True,timeout=240)
    ref,*lines=p.stdout.splitlines()
    assert ref==fixture(t[0]) and ''.join(x[0] for x in lines)==t[-1]
    arms=[]
    for x in sorted(lines):
        *f,data=x.split(' ')
        arms.append([*map(int,f[1:]),data])
    return [t,score([t,ref,arms])[:2],p.stderr.count('extra '),p.stderr.count('extra 1'),[x[8] for x in arms],arms[0][-1]!=arms[1][-1]]

if __name__=='__main__':
    build(Path('refined475'))
    print(json.dumps(trial([4730005,-3,75,20,1,6,300,2700,'dual','01'])),flush=True)
    rows=[[4750001+j,n,75*k,20*k,[1,2,.5][j%3],[6,0,-6][j%3],300,2700,m,'01' if k==1 else '10']
          for j in range(8) for k in [(-1)**j] for m,n in [('dual',-3),('dual',8),('single',-3),('null',-3)]]
    with ThreadPoolExecutor(4) as pool:
        for r in pool.map(trial,rows):print(json.dumps(r),flush=True)
