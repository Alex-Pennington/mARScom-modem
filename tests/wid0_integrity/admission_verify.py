# SPDX-License-Identifier: GPL-3.0-or-later
"""Verify fresh changed deliveries, no truth used in decisions."""
import delay_trace as d
from rescore import json,subprocess,concurrent,Counter
import sys
def check(row):
    t,m,a=row
    assert list(map(list,d.run(t,m,'3210',False)[0]))==a[::-1]
    if m=='dual':
        seed,n,h,p=t
        x,y,z=subprocess.run(['scratch/b2',str(seed),'short',str(n),str(h),str(p)],capture_output=True,text=True,check=True).stdout.splitlines()
        acq,ident,eom,end,count=map(int,y.split())
        assert a[0][0]==('M' if not eom else 'E' if ident and end==len(x)*4 and x==z else 'W')
    return row
if __name__=='__main__':
    for f in sys.argv[1:]:
        rows=list(map(json.loads,open(f)))
        assert len({(*t,m) for t,m,a in rows})==len(rows)==272
        changes=[r for r in rows if len(set(x[0] for x in r[2]))>1]
        with concurrent.futures.ThreadPoolExecutor(4) as pool:
            for r in pool.map(check,changes):print(r,flush=True)
        for i in range(1,4):
            print(i,Counter((m,t[1],a[0][0]+a[i][0]) for t,m,a in rows if a[0][0]!=a[i][0]))
