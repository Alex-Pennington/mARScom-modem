# SPDX-License-Identifier: GPL-3.0-or-later
"""Run from generate.py build directory. Uses scratch copies only."""
from pathlib import Path
import subprocess,shutil,sys,json,concurrent.futures
from collections import Counter

root=Path('rescore-build')
names=['stock','shorter','post','both','center','center3','mix','postmix']
def sub(s,a,b):
    if s.count(a)!=1: raise ValueError(a)
    return s.replace(a,b)
def build():
    root.mkdir(exist_ok=True)
    shutil.copytree('scratch/m110d',root/'m110d',dirs_exist_ok=True)
    h=root/'m110d/appd_walsh.h'
    s=h.read_text()
    s=sub(s,'inline void decode_walsh(','''inline int arm=0;
inline void decode_walsh(''')
    s=sub(s,'double mw[4];','''if (arm==2 || arm==3 || arm==7)
                for(int o=0;o<NF;++o) used[i][o]=o==R || pw[o]>fing_min;
            double mw[4];''')
    s=sub(s,'if (!used[i][o]) continue;', '''if (!used[i][o] || ((arm==4 || arm==5) && o!=R)) continue;
                const int radius=(arm==1 || arm==3 || arm==5)?3:8;''')
    s=sub(s,'i - 8); j <= std::min(nsym - 1, i + 8)','i - radius); j <= std::min(nsym - 1, i + radius)')
    s=sub(s,'9 - std::abs(j - i)','radius + 1 - std::abs(j - i)')
    s=sub(s,'std::conj(gain)) / observations;', '''std::conj(gain)) / observations;
                if (arm==6 || arm==7)
                    for(int d=0;d<4;++d) m[d]+=0.5*std::norm(corr[i][o*4+d]);''')
    h.write_text(s)
    h=root/'m110d/appd_rx.h'
    s=h.read_text()
    s=sub(s,'            decode_walsh({','''            const auto saved=r;
            for(const char *p=std::getenv("ARMS");*p;++p){
            arm=*p-'0'; r=saved;
            decode_walsh({''')
    s=sub(s,'rate_}, r);',r'''rate_}, r);
            std::printf("D %d %d %d %d %ld ",arm,r.acquired,r.wid.checksum_ok,r.wid.interleaver,r.eom_bit);
            for(unsigned char b:r.bytes) std::printf("%02x",b);
            std::puts("");
            }''')
    h.write_text(s)
    shutil.copy('scratch/bench.cpp',root/'bench.cpp')
    subprocess.run(['g++','-O2','-std=c++17','-pthread','-Irescore-build','-Iscratch','-DM110D_WALSH_FING_THR=2.0','rescore-build/bench.cpp','-o','rescore-build/check'],check=True)

def run(task):
    import os
    seed,mode,snr,hz,ppm,arms=task
    p=subprocess.run(['rescore-build/check',*map(str,task[:5])],env=dict(os.environ,ARMS=arms),stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,text=True,check=True,timeout=120)
    truth,*lines=p.stdout.splitlines()
    results={}
    for line in lines:
        if not line.startswith('D '):continue
        _,a,acq,ok,il,end,got=line.split(' ')
        errors=sum((x^y).bit_count() for x,y in zip(bytes.fromhex(truth),bytes.fromhex(got)))
        status='M' if int(end)<0 else 'E' if ok=='1' and int(il)==(1 if mode=='short' else 3) and got==truth and int(end)==4*len(truth) else 'W'
        results[a]=status+str(errors)
    if not results and lines[-2].split()[1]=='1': raise ValueError('missing arm trace')
    if results and list(results)!=list(arms):raise ValueError(task)
    return [*task[:5],*[results.get(a,'M0') for a in arms]]

def panel(tasks,path):
    with concurrent.futures.ThreadPoolExecutor(5) as pool,open(path,'x') as f:
        for row in pool.map(run,tasks):
            print(*row,flush=True)
            print(json.dumps(row),file=f,flush=True)

if __name__=='__main__':
    build()
    tasks=[(seed,'short',8,0,0,'01234567') for seed in [4550021,4550023]]
    from generate import cells
    for mode,i,seed in [('long',0,4540020),('long',3,4540020),('short',0,4540022),('short',1,4540019),('short',1,4540020),('short',2,4540017),('short',3,4540007),('short',3,4540020),('short',4,4540022),('short',5,4540007),('short',5,4540008),('short',6,4540017)]:
        hz,ppm,snr=cells[i]
        tasks.append((seed,mode,snr,hz,ppm,'01234567'))
    panel(tasks,'isolation.jsonl')
