# SPDX-License-Identifier: GPL-3.0-or-later
"""Run after eom_trace.build(). P, selective S, and endpoint lock L.
Fresh 4710001-4711116. Predeclared primary S vs stock on weak dual cases.
Require no new wrong, no exact losses across all cells, no noise accepts,
paired exact gains (two-sided sign p<.05) and an observed avoided exposure.
No promotion without replication. L is a conservative comparator."""
from eom_trace import *
from predictive_panel import jobs
def decode(t,order):
    p=subprocess.run(['eom-trace/check',str(t[0]),'short',*map(str,t[1:-1]),order],capture_output=True,text=True,check=True,timeout=180)
    truth,*lines=p.stdout.splitlines()
    assert ''.join(l[0] for l in lines)==order
    results={}
    for l in lines:
        *f,got=l.split(' ')
        arm,acq,ident,eom,end,count,calls,changes,blocked=map(int,f[:9])
        results[arm]=[acq,ident,eom,end,count,calls,changes,blocked,got]
    evidence=[]
    for l in p.stderr.splitlines():
        if l.startswith('T '):
            _,i,q,ag,alt,changed,u,v,w=l.split()
            evidence.append([int(i),float(ag),int(changed),int(u!=v),int(v!=w)])
    return truth,results,evidence
def decide(stock,p,ev):
    # No reference bits, injected settings or seed. Fall back to the full
    # stock decision on endpoint loss or displacement. Evaluate earlier
    # complete payload blocks only if P newly supplies an EOM.
    if stock[2] and (not p[2] or stock[3]!=p[3]):return stock,stock,'displaced'
    if p[2] and not stock[2]:
        prior=[e for e in ev if 40*(e[0]+1)<=p[3]]
        if len(prior)!=p[3]//40 or any(e[1]<=.80 for e in prior):
            return stock,stock,'held'
        return p,stock,'allow'
    return p,p,'same'
def trial(t):
    truth,r,ev=decode(t,'1')
    p=r[1]
    # P makes no change to stock execution until it blocks an override.
    if p[7]:
        ref,b,_=decode(t,'0')
        assert ref==truth
        a=b[0]
    else:a=p
    assert a[:2]==p[:2]
    s,l,gate=decide(a,p,ev)
    def status(x):
        return 'M' if not x[2] else 'E' if t[8]!='null' and x[1] and x[3]==len(truth)*4 and x[-1]==truth else 'W'
    codes=''.join(map(status,[a,p,s,l]))
    if gate!='same' or len(set(codes))>1:
        ref,b,v=decode(t,'01')
        assert ref==truth and b[0]==a and b[1]==p and ev==v
    return [t[:-1],codes,gate,a[:-1],p[:-1],ev if p[7] else []]
def fresh():
    for t in jobs():
        t[0]+=10000
        yield t
if __name__=='__main__':
    base=list(jobs())
    for i,want in [(83,'MWMM'),(42,'MEEM'),(162,'MEEM'),(180,'WEEE')]:
        r=trial(base[i-1]);print(r[:3],flush=True);assert r[1]==want
    tasks=list(fresh())
    path=Path('eom471.jsonl')
    prior=list(map(json.loads,path.open())) if path.exists() else []
    assert [x[0] for x in prior]==[t[:-1] for t in tasks[:len(prior)]]
    with concurrent.futures.ThreadPoolExecutor(7) as pool,path.open('a') as f:
        for row in pool.map(trial,tasks[len(prior):]):print(json.dumps(row),file=f,flush=True)
