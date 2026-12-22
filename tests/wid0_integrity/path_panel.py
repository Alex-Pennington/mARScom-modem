# SPDX-License-Identifier: GPL-3.0-or-later
"""Frozen SHORT pilot, filtered Moderate, 24 seed clusters (4580001..24).
Primary arm 1: closed path training and 0.5 energy only on first-pass agreement.
Ablation 4: closed training alone. Require net exact gain, no paired exact losses,
no newly wrong delivery, no +8 regression. No production promotion."""
from training import build
import os,subprocess,json
from concurrent.futures import ThreadPoolExecutor
from collections import Counter

def one(task):
    seed,snr,hz,ppm=task
    args=[str(seed),'short',str(snr),str(hz),str(ppm)]
    p=subprocess.run(['train-test/check',*args],env=dict(os.environ,ARMS='041'),capture_output=True,text=True,check=True,timeout=120)
    truth,*lines=p.stdout.splitlines()
    rec=[l.split(' ') for l in lines if l.startswith('D ')]
    if not rec:
        if lines[-2].split()[1:3]!=['0','0']:raise ValueError(task)
        return 'MMM'
    if [r[1] for r in rec]!=list('041') or len({tuple(r[2:5]) for r in rec})!=1:raise ValueError(task)
    if seed in (4580001,4570002):
        t,meta,got=subprocess.run(['scratch/b2',*args],check=True,capture_output=True,text=True,timeout=120).stdout.splitlines()
        if (t,meta.split()[3],got)!=(truth,rec[0][5],rec[0][6]):raise ValueError('stock mismatch')
    return ''.join('M' if int(r[5])<0 else 'E' if r[3:5]==['1','1'] and int(r[5])==4*len(truth) and r[6]==truth else 'W' for r in rec)

if __name__=='__main__':
    build(False)
    for t in [(4570002,-3,75,20),(4550021,8,0,0),(4550023,8,0,0),(4570019,-3,75,20),(4560009,-3,-75,-20)]:
        print('development',t,one(t),flush=True)
    with ThreadPoolExecutor(5) as pool,open('path_panel.jsonl','x') as out:
        for cell in [(-3,75,20),(-3,-75,-20),(-3,0,0),(8,0,0)]:
            tasks=[(seed,*cell) for seed in range(4580001,4580025)]
            results=list(pool.map(one,tasks))
            for t,r in zip(tasks,results): print(json.dumps([*t,r]),file=out,flush=True)
            print(cell,Counter(results),flush=True)
