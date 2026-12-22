# SPDX-License-Identifier: GPL-3.0-or-later
"""Disjoint 472 follow-up after 4710427. Keep S threshold, require disagreement D.
Use 16 fresh per weak dual cell and all prior control counts. Independently
stress-test prefix flag on all correctly located deliveries as IF restored.
The latter is a diagnostic, never added to actual delivery outcomes."""
from eom_screen import *
from collections import Counter
def challenge():
    for i,t in enumerate(fresh()):
        if i<864 and i%32>=16:continue
        t[0]+=10000
        yield t
def flags(end,ev):
    prior=[x for x in ev if (x[0]+1)*40<=end]
    missing=len(prior)!=end//40
    low=[x for x in prior if x[1]<=.80]
    return [int(missing or bool(low)),int(missing or any(x[3] or x[4] for x in low))]
def test(t):
    truth,r,ev=decode(t,'1')
    p=r[1]
    a=decode(t,'0')[1][0] if p[7] else p
    s,l,gate=decide(a,p,ev)
    low,unstable=flags(p[3],ev)
    d=a if gate=='displaced' or (gate!='same' and unstable) else p
    def status(x):
        return 'M' if not x[2] else 'E' if t[8]!='null' and x[1] and x[3]==len(truth)*4 and x[-1]==truth else 'W'
    c=''.join(map(status,[a,p,s,l,d]))
    if gate!='same' or len(set(c))>1:
        ref,b,v=decode(t,'01')
        assert ref==truth and b[0]==a and b[1]==p and v==ev
    # Retrospective only. Require full prefix bytes and correct end position.
    label='-'
    if p[2] and p[3]==len(truth)*4 and t[8]!='null' and p[3]>=40:
        n=p[3]//40*10
        label='clean' if truth[:n]==p[-1][:n] else 'bad'
    return [t[:-1],c,gate,label,low,unstable]
if __name__=='__main__':
    # D is exploratory. Same zero-regression and two-sided exact sign gate
    # as S, plus actual blocked wrong restoration, replication required.
    for t in [list(jobs())[82],list(fresh())[426]]:print(test(t),flush=True)
    with concurrent.futures.ThreadPoolExecutor(5) as pool,open('eom472.jsonl','x') as f:
        for r in pool.map(test,challenge()):print(json.dumps(r),file=f,flush=True)
