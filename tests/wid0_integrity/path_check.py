# SPDX-License-Identifier: GPL-3.0-or-later
"""Recheck original standalone delivery on every changed pair and one seed per cell."""
import subprocess,json
from collections import Counter
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor

def verify(row):
    seed,snr,hz,ppm,r=row
    p=subprocess.run(['scratch/b2',str(seed),'short',str(snr),str(hz),str(ppm)],text=True,capture_output=True,check=True,timeout=120)
    truth,meta,got=p.stdout.splitlines()
    _,ident,eom,end,_=map(int,meta.split())
    stock='M' if not eom else 'E' if ident and end==4*len(truth) and truth==got else 'W'
    if stock!=r[0]: raise ValueError(row)

for name,first,n in [('path_panel',4580001,24),('closed_confirm',4590001,48)]:
    rows=list(map(json.loads,Path(name+'.jsonl').read_text().splitlines()))
    keys={(s,n,h,p) for s,n,h,p,_ in rows}
    if len(rows)!=4*n or keys!={(i,*c) for i in range(first,first+n) for c in [(-3,75,20),(-3,-75,-20),(-3,0,0),(8,0,0)]}:raise ValueError(name)
    check=[r for r in rows if len(set(r[-1]))>1 or r[0]==first]
    with ThreadPoolExecutor(4) as pool: list(pool.map(verify,check))
    print(name,len(check),'stock checks passed')
    for j in range(3):print(j,Counter(r[-1][j] for r in rows),Counter(r[-1][0]+r[-1][j] for r in rows))
