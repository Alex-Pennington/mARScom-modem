# SPDX-License-Identifier: GPL-3.0-or-later
"""Independent arm 2 replication. Filtered Moderate SHORT, seeds 4610001..64,
negative combined offsets as primary, positive and +8 controls. Require at least
two distinct primary exact gains and no paired loss or newly wrong anywhere.
No promotion. Local only."""
from position import trial,build,json,concurrent
from collections import Counter
import subprocess

def pair(task):
    r=trial(task,False,'02')
    if r[0]!=r[1] or task[0]==4610001:
        seed,snr,hz,ppm=task
        p=subprocess.run(['scratch/b2',str(seed),'short',str(snr),str(hz),str(ppm)],capture_output=True,text=True,check=True,timeout=120)
        truth,meta,got=p.stdout.splitlines()
        _,ident,eom,end,_=map(int,meta.split())
        stock='M' if not eom else 'E' if ident and end==4*len(truth) and truth==got else 'W'
        if stock!=r[0][0]:raise ValueError(task)
    return r
if __name__=='__main__':
    build(False)
    with concurrent.futures.ThreadPoolExecutor(5) as pool,open('position_replication.jsonl','x') as f:
        for cell in [(-3,-75,-20),(-3,75,20),(8,0,0)]:
            tasks=[(i,*cell) for i in range(4610001,4610065)]
            results=list(pool.map(pair,tasks))
            for t,r in zip(tasks,results):print(json.dumps([*t,*r]),file=f,flush=True)
            print(cell,Counter(x[0]+y[0] for x,y in results),flush=True)
