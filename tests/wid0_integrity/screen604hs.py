# SPDX-License-Identifier: GPL-3.0-or-later
"""Run a bounded comparison on the six documented 604hr observations."""
from pathlib import Path
from tempfile import TemporaryDirectory
import subprocess
from joint604hr import PANEL,account
from kit604hs import build

ORDER=(0,3,1,2,4,5)


def parse(text):
    ref,a,b=text.splitlines()
    arms=[]
    for idx,line in enumerate([a,b]):
        fields=line.split()
        if len(fields)!=10 or int(fields[0])!=idx or len(fields[-1])!=len(ref):
            raise ValueError('incomplete or invalid arm')
        row=list(map(int,fields[1:6]))
        if row[:4]!=[1,1,1,4*len(ref)]:
            raise ValueError('endpoint lost')
        errors=account(ref,fields[-1],None)[2]
        arms.append((row,errors,list(map(int,fields[6:9])),fields[-1]))
    return ref,arms


def summarize(records):
    totals=[0,0]
    times=[[0,0,0] for _ in totals]
    for seed,out,trace in records:
        ref,arms=parse(out)
        diff=[i for i,(x,y) in enumerate(zip(arms[0][3],arms[1][3])) if x!=y]
        assert arms[0][0]==arms[1][0]
        errors=[a[1] for a in arms]
        assert errors[1]<=errors[0]
        for i,(_,n,(cpu,wall,rss),_) in enumerate(arms):
            totals[i]+=int(n==0)
            times[i][0]+=cpu
            times[i][1]+=wall
            times[i][2]=max(times[i][2],rss)
        print(seed,'endpoint',4*len(ref),'errors',errors,'changed words',
              sorted({i//10 for i in diff}),'trace',trace.strip())
    print('exact',totals,'costs ns ns KiB',times)
    return totals


def main():
    with TemporaryDirectory() as tmp:
        d=Path(tmp)
        exe=d/'pair'
        build(exe)
        rows=[]
        for i in ORDER:
            order,args=PANEL[i]
            p=subprocess.run(list(map(str,[exe,args[0],'short',*args[1:],'both',order,d/'wave'])),
                             capture_output=True,text=True,check=True,timeout=220)
            rows.append((args[0],p.stdout,p.stderr))
        assert summarize(rows)==[2,2]


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    main()
