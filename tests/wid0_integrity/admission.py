# SPDX-License-Identifier: GPL-3.0-or-later
"""Diagnostic only. Run candidate_trace.build() first."""
from candidate_trace import Path,sub,subprocess,shutil
import os
cases=[(4640014,-75,-20,4),(4640021,75,20,2)]
def build():
    root=Path('admission')
    shutil.copytree('candidate-trace',root,dirs_exist_ok=True)
    h=root/'m110d/appd_walsh.h'
    s=sub(h.read_text(),'alt_wins = aa > an;',r'''alt_wins = aa > an;
                std::fprintf(stderr,"ALT %.7f %.7f\n",aa,an);''')
    s=sub(s,'if (!weak_block && bq < 0.32 && ip->input_bits == 40 && alt_wins) {',r'''int arm=idx==std::atoi(std::getenv("TARGET"))?std::atoi(std::getenv("ARM")):0;
        if(arm==4)refined=v;
        if (!weak_block && (bq < 0.32 || (arm&1)) && ip->input_bits == 40 && (alt_wins || (arm&2))) {''')
    h.write_text(s)
    subprocess.run(['g++','-O2','-std=c++17','-pthread','-Iadmission','-DM110D_WALSH_FING_THR=2.0',str(root/'bench.cpp'),'-o',str(root/'check')],check=True)
if __name__=='__main__':
    build()
    for seed,hz,ppm,idx in cases:
        args=[str(seed),'short','8',str(hz),str(ppm)]
        for arm in range(5):
            p=subprocess.run(['admission/check',*args],env=dict(os.environ,TARGET=str(idx),ARM=str(arm)),capture_output=True,text=True,check=True)
            if arm==0: assert p.stdout==subprocess.run(['scratch/b2',*args],capture_output=True,text=True,check=True).stdout
            truth,meta,got=p.stdout.splitlines()
            events=[x for x in p.stderr.splitlines() if x.startswith(('ALT ','BLOCK ','DELAY ','SEARCH ','FINAL '))]
            j=next(i for i,x in enumerate(events) if x.startswith('BLOCK %d '%idx))
            print(seed,arm,truth==got,meta,events[j-1:next(i for i in range(j,len(events)) if events[i].startswith('FINAL '))+1],flush=True)
