# SPDX-License-Identifier: GPL-3.0-or-later
"""Read two private TASK/result.json trees. Never treat bridge tasks as fresh."""
from collections import Counter,defaultdict
from pathlib import Path
import math,sys,json,statistics
from pool_verify import verify,w
def load(directory,arch):
    expected={t for t,s,r in w['tasks'](arch)}
    if {p.parent.name for p in Path(directory).glob('*/result.json')}!=expected:raise ValueError('task roster')
    main=[];bridge={}
    for task,seed,_ in w['tasks'](arch):
        rows=verify(Path(directory)/task/'result.json',task,seed,arch)
        if task=='smoke':continue
        for row in rows:
            if row[0][0]>=5000000:bridge[row[0][0]]=row
            else:main.append(row)
    if len(main)!=11184 or len(bridge)!=144:raise ValueError('coverage')
    return main,bridge
def summary(rows):
    counts=Counter(w['score'](r) for r in rows)
    wins=sum(n for c,n in counts.items() if c[0]!='E' and c[2]=='E')
    losses=sum(n for c,n in counts.items() if c[0]=='E' and c[2]!='E')
    wrong=sum(n for c,n in counts.items() if c[0]!='W' and c[2]=='W')
    total=wins+losses
    p=min(1,2*sum(math.comb(total,i) for i in range(min(wins,losses)+1))/2**total)
    out=dict(n=len(rows),paired=counts,gains=wins,losses=losses,new_wrong=wrong,p=p,
             delta_pp=100*(wins-losses)/len(rows))
    for i,name in enumerate(['stock','predictive']):
        arms=[r[2][i] for r in rows]
        cpu=sum(x[8] for x in arms)/1e9
        out[name]=dict(acquired=sum(x[0] for x in arms),identified=sum(x[1] for x in arms),
            cpu_s=cpu,peak_process_kib=max(x[12] for x in arms),median_ms=statistics.median(x[9] for x in arms)/1e6,
            checks=sum(x[6] for x in arms),blocked=sum(x[7] for x in arms),predict_s=sum(x[11] for x in arms)/1e9)
    return out
def report(arm,x86):
    a,ab=load(arm,'aarch64')
    b,bb=load(x86,'x86_64')
    def normalized(r):return [r[0],r[1],[(x[:8],x[-1]) for x in r[2]]]
    diff=[i for i in ab if normalized(ab[i])!=normalized(bb[i])]
    result={'bridge_differences':diff}
    for arch,rows in [('arm64',a),('x86_64',b),('combined',a+b)]:
        cells=defaultdict(list)
        for r in rows:
            t=r[0]
            cells[str(t[1:9])].append(r)
        result[arch]=dict(all_cases=summary(rows),primary=summary([r for r in rows if r[0][8]=='dual' and r[0][1]!=8 and r[0][0] not in range(4900000,4900016)]),
                         cells={k:summary(v) for k,v in cells.items()})
    return result
if __name__=='__main__':print(json.dumps(report(*sys.argv[1:]),sort_keys=True,indent=2))
