# SPDX-License-Identifier: GPL-3.0-or-later
from rescore_holdout import arms, cells, tasks
from pathlib import Path
import json,random
from collections import Counter
rows=list(map(json.loads,Path('holdout.jsonl').read_text().splitlines()))
if [r[:5] for r in rows]!=[list(t[:5]) for t in tasks]: raise ValueError('incomplete')
for j,a in enumerate(arms):
    pairs=Counter((r[5][0]+r[5+j][0]) for r in rows)
    delta=[sum(int(r[5+j][0]=='E')-int(r[5][0]=='E') for r in rows if r[0]==seed) for seed in range(4560001,4560025)]
    rng=random.Random(4560999)
    draws=sorted(sum(rng.choices(delta,k=24))*100/96 for i in range(10000))
    print(a,dict(pairs),sum(delta),round(draws[249],2),round(draws[9749],2))
    for cell in cells:
        print(cell,dict(Counter(r[5+j][0] for r in rows if tuple(r[2:5])==cell)))
