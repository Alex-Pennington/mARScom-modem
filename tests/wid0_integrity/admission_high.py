# SPDX-License-Identifier: GPL-3.0-or-later
"""First 128 high-SNR cases were all exact. Fixed extension, no retuning.
Use existing admission_screen binary. Report controls and losses together."""
from admission_screen import trial,concurrent,json,Counter
from admission_verify import check
jobs=[((i,8,k*75,k*20),'dual') for i in range(4660001,4660129) for k in (1,-1)]
with concurrent.futures.ThreadPoolExecutor(5) as pool,open('admit4660000.jsonl','x') as f:
    counts=Counter()
    for row in pool.map(trial,jobs):
        print(json.dumps(row),file=f,flush=True)
        key=''.join(x[0] for x in row[2])
        counts[key]+=1
        if key!='EEEE':print(check(row),flush=True)
    print(counts)
