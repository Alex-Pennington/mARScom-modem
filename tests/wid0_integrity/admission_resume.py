# SPDX-License-Identifier: GPL-3.0-or-later
"""Normalize in-memory tuples to JSON lists before checking. Resume prefix."""
from admission_screen import trial,concurrent,json,Counter
from admission_verify import check
from pathlib import Path
jobs=[((i,8,k*75,k*20),'dual') for i in range(4660001,4660129) for k in (1,-1)]
path=Path('admit4660000.jsonl')
rows=list(map(json.loads,path.open())) if path.exists() else []
assert [(tuple(t),m) for t,m,a in rows]==jobs[:len(rows)]
with concurrent.futures.ThreadPoolExecutor(5) as pool,path.open('a') as f:
    for row in pool.map(trial,jobs[len(rows):]):
        print(json.dumps(row),file=f,flush=True)
rows=list(map(json.loads,path.open()))
assert len(rows)==256
for row in rows:
    if any(x[0]!='E' for x in row[2]):print(check(row),flush=True)
print(Counter(''.join(x[0] for x in a) for t,m,a in rows))
