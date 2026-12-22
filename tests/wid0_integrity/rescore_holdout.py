"""Frozen SHORT screen. 24 independent seeds x four conditions. Primary shorter radius, exploratory post mask, joint, half energy and post plus energy. Require more exact overall, no paired exact losses, no newly wrong deliveries, no +8 dB regression. Pilot only. No retuning or promotion."""
# SPDX-License-Identifier: GPL-3.0-or-later
from rescore import panel,run
from collections import Counter
from pathlib import Path
import json,subprocess
arms='012367'
cells=[(8,0,0),(-3,0,0),(-3,75,20),(-3,-75,-20)]
tasks=[(seed,'short',*cell,arms) for seed in range(4560001,4560025) for cell in cells]

def independent(row):
    p=subprocess.run(['scratch/b2',*map(str,row[:5])],capture_output=True,text=True,check=True,timeout=120)
    truth,info,got=p.stdout.splitlines()
    _,ok,e,end,_=map(int,info.split())
    status='M' if not e else 'E' if ok and end==4*len(truth) and got==truth else 'W'
    errors=sum((a^b).bit_count() for a,b in zip(bytes.fromhex(truth),bytes.fromhex(got)))
    if row[5]!=status+str(errors): raise ValueError(row)
if __name__=='__main__':
    dev=list(map(json.loads,Path('isolation.jsonl').read_text().splitlines()))
    if len(dev)!=14: raise ValueError('incomplete')
    for row in dev: independent(row)
    print('stock parity 14/14',flush=True)
    panel(tasks,'holdout.jsonl')
    rows=list(map(json.loads,Path('holdout.jsonl').read_text().splitlines()))
    if [row[:5] for row in rows]!=[list(t[:5]) for t in tasks]: raise ValueError('task mismatch')
    for row in rows[:4]: independent(row)
    for cell in cells:
        for j,a in enumerate(arms):
            print(cell,a,Counter(r[5][0]+r[5+j][0] for r in rows if tuple(r[2:5])==cell))
