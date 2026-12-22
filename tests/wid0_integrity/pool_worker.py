# SPDX-License-Identifier: GPL-3.0-or-later
"""Synthetic WID 0, native receiver on the assigned worker. No network."""
import itertools,json,platform,subprocess,sys
from pathlib import Path
BANDS=((300,2700),(450,2550),(300,2350))
WIDTH=16
SMOKE='214d6a5670505e412536695c427e2b723e7b535c5c416539564a385c4c4e41235829433e315933385d373053385a372974223f2a6868'
def design(arch):
    base={'aarch64':4800000,'x86_64':4900000}[arch]
    rows=[]
    for mode,snrs,reps in [('dual',[-5,-3,-1],64),('dual',[8],8),('single',[-5,-3,-1],16),('null',[-3],16)]:
        taps=list(itertools.product([0.5,1,2],[-6,0,6])) if mode=='dual' else [(1,0)]
        for j,n,(delay,power),(lo,hi),k in itertools.product(range(reps),snrs,taps,BANDS,[1,-1]):
            seed=base+len(rows)
            rows.append([seed,n,k*75,k*20,delay,power,lo,hi,mode,'10' if (j+(k>0))%2 else '01'])
    assert len(rows)==11184
    for i in range(144):
        rows.append([5000000+i,*rows[i][1:]])
    return rows
def tasks(arch):
    yield 'smoke',4540999,[[4540999,8,0,0,1,0,300,2700,'dual','01']]
    rows=design(arch)
    for i in range(0,len(rows),WIDTH):
        yield 'batch-%04d'%(i//WIDTH),rows[i][0],rows[i:i+WIDTH]
def batch(task,seed,arch):
    for name,first,rows in tasks(arch):
        if task==name and str(first)==str(seed):return rows
    raise ValueError('unknown task or seed')
def decode(t):
    r=subprocess.run([str(Path(__file__).resolve().with_name('receiver')),str(t[0]),'short',*map(str,t[1:])],capture_output=True,text=True,check=True,timeout=180)
    truth,*lines=r.stdout.splitlines()
    if ''.join(x[0] for x in lines)!=t[-1]:raise ValueError('arm order')
    pair=[]
    for x in sorted(lines):
        *f,got=x.split(' ')
        pair.append([*map(int,f[1:]),got])
    return [t,truth,pair]
def score(row):
    t,truth,(a,p)=row
    def label(x):
        return 'M' if not x[2] else 'E' if t[8]!='null' and x[1] and x[3]==len(truth)*4 and x[-1]==truth else 'W'
    locked=p if (a[2],a[3])==(p[2],p[3]) else a
    return ''.join(map(label,[a,p,locked]))
if __name__=='__main__':
    task,seed,arch,dest=sys.argv[1:]
    if arch!=platform.machine():raise ValueError('architecture')
    rows=[decode(t) for t in batch(task,seed,arch)]
    (Path(dest)/'result.json').write_text(json.dumps([task,arch,rows],separators=(',',':'))+'\n')
