# SPDX-License-Identifier: GPL-3.0-or-later
"""Fresh SHORT validation, seeds 4600001..48 x four cells. Primary arm 9
downweights path conflicts to 1/4. Arm 2 does so only at lags 3–4. Arm 6 caps
triangular weights at five. Require gains across >=2 seeds, no paired exact loss,
no newly wrong report and no +8 dB degradation. No tuning or promotion."""
from position import build,trial,concurrent,json
from collections import Counter
import random,subprocess
arms='0926'
cells=[(-3,0,0),(-3,75,20),(-3,-75,-20),(8,0,0)]
def check(t):
    r=trial(t,False,arms)
    if len(set(r))>1 or t[0]==4600001:
        seed,snr,hz,ppm=t
        p=subprocess.run(['scratch/b2',str(seed),'short',str(snr),str(hz),str(ppm)],capture_output=True,text=True,check=True,timeout=120)
        truth,meta,got=p.stdout.splitlines()
        _,ident,eom,end,_=map(int,meta.split())
        status='M' if not eom else 'E' if ident and end==4*len(truth) and truth==got else 'W'
        if status!=r[0][0]:raise ValueError(t)
    return ''.join(x[0] for x in r)

def report(rows):
    if len(rows)!=192 or {(i,s,h,p) for i,s,h,p,r in rows}!={(i,*c) for i in range(4600001,4600049) for c in cells}:raise ValueError('grid')
    for j,arm in enumerate(arms):
        delta=Counter()
        for i,s,h,p,r in rows:delta[i]+=int(r[j]=='E')-int(r[0]=='E')
        rng=random.Random(4600999)
        draws=sorted(sum(rng.choices(list(delta.values()),k=48))*100/192 for _ in range(10000))
        print(arm,Counter(r[0]+r[j] for *_,r in rows),draws[249],draws[9749])
if __name__=='__main__':
    build(False)
    rows=[]
    with concurrent.futures.ThreadPoolExecutor(5) as pool,open('position_confirm.jsonl','x') as f:
        for cell in cells:
            tasks=[(i,*cell) for i in range(4600001,4600049)]
            results=list(pool.map(check,tasks))
            for t,r in zip(tasks,results):
                rows.append([*t,r])
                print(json.dumps(rows[-1]),file=f,flush=True)
            print(cell,Counter(results),flush=True)
    report(rows)
