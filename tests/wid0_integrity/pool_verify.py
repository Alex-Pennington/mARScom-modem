# SPDX-License-Identifier: GPL-3.0-or-later
"""Receipt invariants only. Unexpected scientific outcomes remain evidence."""
import sys,json,runpy,re
from pathlib import Path
w=runpy.run_path(str(Path(__file__).resolve().with_name('pool_worker.py')))
def require(x):
    if not x:raise ValueError('invalid evidence')
def verify(file,task,seed,arch):
    name,machine,rows=json.loads(Path(file).read_bytes())
    require((name,machine)==(task,arch))
    require([r[0] for r in rows]==w['batch'](task,seed,arch))
    for t,truth,pair in rows:
        require(len(pair)==2 and re.fullmatch('[0-9a-f]{24,120}',truth) and len(truth)%2==0)
        a,p=pair
        for x in pair:
            require(len(x)==14 and all(type(v)==int for v in x[:-1]))
            acq,ident,eom,end,count,calls,proposed,blocked,cpu,wall,rec,extra,rss,got=x
            require(all(v in (0,1) for v in x[:3]) and count>=0 and 0<=blocked<=proposed<=calls)
            require(wall>0 and cpu>0 and rss>=0 and 0<=extra<=rec<=cpu)
            require(re.fullmatch('(?:[0-9a-f]{2})*',got) and ((eom and end>=0 and len(got)==2*(end//8)) or (not eom and end==-1)))
        require(a[:2]==p[:2] and a[7]==a[11]==0)
        if not p[7]:require(a[:8]==p[:8] and a[-1]==p[-1])
        if task=='smoke':require(truth==w['SMOKE'] and w['score']([t,truth,pair])=='EEE' and not p[7])
    return rows
if __name__=='__main__':
    task,seed,arch,dest,code=sys.argv[1:]
    require(code=='0')
    verify(Path(dest)/'result.json',task,seed,arch)
