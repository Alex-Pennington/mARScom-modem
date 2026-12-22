# SPDX-License-Identifier: GPL-3.0-or-later
"""Fresh diagnostic, 12 matched groups. No rule tuning. Requiring exact
agreement to protect a word is rejected on any lost full repair.
Compare pre-recovery words on P trajectory, all traced in-range blocks and
changed proposals separately. No labels used in decoder. No promotion."""
from concurrent.futures import ThreadPoolExecutor
from collections import Counter
import json, subprocess
from payload_audit import fixture
from pool_worker import score

def cases():
    for j in range(12):
        seed=4730001+j
        k=(-1)**j
        for mode,n in [('dual',-3),('dual',8),('single',-3),('null',-3)]:
            yield [seed,n,75*k,20*k,[0.5,1,2][j%3],[-6,6][(j//3)%2],
                   300,2700,mode,'01' if j%4 in (0,3) else '10']

def trial(t):
    p=subprocess.run(['eom-trace/check',str(t[0]),'short',*map(str,t[1:])],
                     text=True,capture_output=True,check=True,timeout=180)
    truth,*lines=p.stdout.splitlines()
    assert truth==fixture(t[0]) and ''.join(l[0] for l in lines)==t[-1]
    arms=[]
    for l in sorted(lines):
        *f,got=l.split(' ')
        arms.append([*map(int,f[1:]),got])
    labels=score([t,truth,arms])
    bits=''.join(format(x,'08b') for x in bytes.fromhex(truth+'4b65a5b2'))
    bits+='0'*(-len(bits)%40)
    rows=[]
    for l in p.stderr.splitlines():
        if not l.startswith('T '):continue
        _,i,q,ag,alt,changed,u,v,w=l.split()
        i=int(i)
        if t[8]=='null' or not 0<=i<len(bits)//40:continue
        ref=int(bits[40*i:40*i+40],2)
        rows.append([i,int(changed),int(u==v),*( (int(x)^ref).bit_count() for x in (u,v,w))])
    return [t,labels,arms[1][6],rows]

def report(data):
    assert [x[0] for x in data]==list(cases())
    for mode,n in [('dual',-3),('dual',8),('single',-3),('null',-3)]:
        subset=[x for x in data if x[0][8]==mode and x[0][1]==n]
        print(mode,n,Counter(x[1] for x in subset),'proposals',sum(x[2] for x in subset))
        for only in [False,True]:
            print('proposal only' if only else 'all',Counter((eq,int(v==0))
                for t,l,c,rows in subset for i,ch,eq,u,v,w in rows if ch or not only))
        for t,l,c,rows in subset:
            for i,ch,eq,u,v,w in rows:
                if ch or (eq and v): print(t[0],i,ch,eq,u,v,w)

if __name__=='__main__':
    with ThreadPoolExecutor(4) as pool,open('pass473.jsonl','x') as out:
        for row in pool.map(trial,cases()):print(json.dumps(row),file=out,flush=True)
    report(list(map(json.loads,open('pass473.jsonl'))))
