# SPDX-License-Identifier: GPL-3.0-or-later
"""Frozen validation: 48 disjoint seeds 4620001..48 x three SHORT cells.
Primary pooled -3 dB paired exact change, bootstrap clusters of two signs.
Require gains on >=2 distinct seeds, no paired exact loss or new wrong report
in any cell and no +8 degradation. No tuning, no promotion."""
from fit_candidates import build,case,concurrent,json
from collections import Counter
import random
cells=[(-3,-75,-20),(-3,75,20),(8,0,0)]
def report(rows):
    if len(rows)!=144 or {tuple(r[:4]) for r in rows}!={(seed,*cell) for seed in range(4620001,4620049) for cell in cells}:raise ValueError('grid')
    delta=Counter()
    for i,s,h,p,a,b in rows:
        if s==-3:delta[i]+=int(b=='E')-int(a=='E')
        if a!=b: print(i,s,h,p,a,b)
    rng=random.Random(4620999)
    d=sorted(sum(rng.choices(list(delta.values()),k=48))*100/96 for _ in range(10000))
    print(sum(delta.values()),d[249],d[9749])
if __name__=='__main__':
    build()
    rows=[]
    with concurrent.futures.ThreadPoolExecutor(6) as pool,open('fit_validation.jsonl','x') as f:
        for cell in cells:
            counts=Counter()
            tasks=[(i,*cell) for i in range(4620001,4620049)]
            for task,(a,b) in zip(tasks,pool.map(case,tasks)):
                rows.append([*task,a,b])
                print(json.dumps(rows[-1]),file=f,flush=True)
                counts[a[0]+b[0]]+=1
            print(cell,counts,flush=True)
    report(rows)
