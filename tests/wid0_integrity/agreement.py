# SPDX-License-Identifier: GPL-3.0-or-later
"""Run from the generation directory with scratch/b2 and scratch/bench.cpp."""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from collections import Counter
import subprocess, shutil

root=Path('agreement-build')
root.mkdir(exist_ok=True)
shutil.copytree('scratch/m110d',root/'m110d',dirs_exist_ok=True)
h=root/'m110d/appd_walsh.h'
s=h.read_text()
if s.count('if (recovery_delay)')!=1: raise ValueError('unexpected source')
h.write_text(s.replace('if (recovery_delay)','if (recovery_delay && v != refined)'))
subprocess.run(['g++','-O2','-std=c++17','-pthread','-Iagreement-build','-Iscratch',
                '-DM110D_WALSH_FING_THR=2.0','scratch/bench.cpp','-o','agreement-build/check'],check=True)

def pair(task):
    seed,snr=task
    outputs=[]
    for binary in ('scratch/b2','agreement-build/check'):
        cmd=[binary,str(seed),'short',str(snr),'75' if snr==-3 else '0','0']
        r=subprocess.run(cmd,capture_output=True,text=True,timeout=120,check=True)
        truth,info,got=r.stdout.splitlines()
        acquired,ident,eom,end,count=map(int,info.split())
        if not outputs: reference=(truth,acquired,ident)
        if (truth,acquired,ident)!=reference: raise ValueError(task)
        outputs.append('missing' if not eom else 'exact' if ident and end==4*len(truth) and got==truth else 'wrong')
    return tuple(outputs)

print('development',pair((4540019,-3)),flush=True)
with ThreadPoolExecutor(5) as pool:
    for snr in (-3,8):
        tasks=[(seed,snr) for seed in range(4550001,4550025)]
        results=list(pool.map(pair,tasks))
        print(snr,Counter(results),flush=True)
        for t,r in zip(tasks,results):
            if r[0]!=r[1]: print(t,r,flush=True)
