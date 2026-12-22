# SPDX-License-Identifier: GPL-3.0-or-later
"""Frozen second holdout. Use arm 7 only when both report identical EOM position,
otherwise return stock. Require exact gain, no new wrong, no exact loss or
high-SNR degradation. No promotion. Fixed paired SHORT seeds 4570001–4570024."""
from rescore import root,build
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
import os,subprocess,json

def case(task):
    seed,snr,hz,ppm=task
    args=[str(root/'check'),str(seed),'short',str(snr),str(hz),str(ppm)]
    raw=subprocess.run(args,capture_output=True,text=True,env=dict(os.environ,ARMS='07'),check=True,timeout=120)
    truth,*lines=raw.stdout.splitlines()
    records=[x.split(' ') for x in lines if x.startswith('D ')]
    if not records:
        if lines[-2].split()[1:3]!=['0','0']:raise ValueError(task)
        return 'MMM'
    a,b=records
    if a[1]!='0' or b[1]!='7' or a[2:5]!=b[2:5]:raise ValueError(task)
    selected=b if a[5]==b[5] and int(a[5])>=0 else a
    def score(x):
        return 'M' if int(x[5])<0 else 'E' if x[3:5]==['1','1'] and int(x[5])==len(truth)*4 and x[6]==truth else 'W'
    return ''.join(map(score,[a,b,selected]))

if __name__=='__main__':
    build()
    with ThreadPoolExecutor(5) as pool,open('boundary.jsonl','x') as out:
        for cell in [(-3,-75,-20),(-3,75,20),(-3,0,0),(8,0,0)]:
            tasks=[(seed,*cell) for seed in range(4570001,4570025)]
            results=list(pool.map(case,tasks))
            for task,r in zip(tasks,results):print(json.dumps([*task,r]),file=out,flush=True)
            print(cell,Counter(results),flush=True)
