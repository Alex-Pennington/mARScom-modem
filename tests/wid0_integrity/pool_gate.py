# SPDX-License-Identifier: GPL-3.0-or-later
"""Supplement POOL_ENDPOINT.md without altering workers, pins or decision rules.
Run python3 pool_gate.py ARM_EXPORT X86_EXPORT on private verified receipts.
A pass is local screening only. Inspect all bridge mismatches before inference.
"""
from pool_report import report,verify,w,summary
from pathlib import Path
from functools import lru_cache
from hashlib import sha256
import json,sys
# Avoid rebuilding the entire panel for each receipt. Exact ID/seed match.
@lru_cache(maxsize=2)
def roster(arch):
    return {(task,str(seed)):rows for task,seed,rows in w['tasks'](arch)}
def batch(task,seed,arch):
    return roster(arch)[task,str(seed)]
def inspect(root,arch):
    files=[]
    noise=0
    pilot=[]
    bridge=[]
    failures=[]
    for (task,s),expected in roster(arch).items():
        path=Path(root)/task/'result.json'
        rows=verify(path,task,s,arch)
        files.append(f'{task} {sha256(path.read_bytes()).hexdigest()}')
        for row in rows:
            t,truth,(stock,p)=row
            if task=='smoke':continue
            if t[0]>=5000000:bridge.append(row)
            if t[0] in range(4900000,4900016):pilot.append(row)
            a,b,l=w['score'](row)
            if t[8]=='null' and l!='M':noise+=1
            if (a=='E' and l!='E') or (a!='W' and l=='W'):
                failures.append([t[0],a+l])
    return dict(tasks=len(files),digest=sha256(('\n'.join(sorted(files))+'\n').encode()).hexdigest(),
                noise_accepts=noise,pilot=summary(pilot) if pilot else None,bridge=summary(bridge),
                lost_or_new_wrong=failures)
def gate(arm,x86):
    original=w['batch']
    try:
        w['batch']=batch
        r=report(arm,x86)
        audits=[inspect(arm,'aarch64'),inspect(x86,'x86_64')]
    finally:w['batch']=original
    primary=[r[k]['primary'] for k in ('arm64','x86_64','combined')]
    if [p['n'] for p in primary]!=[10368,10352,20720]:raise ValueError('primary size')
    checks=dict(complete=all(a['tasks']==709 and a['bridge']['n']==144 for a in audits),
        bridge_match=not r['bridge_differences'],positive=all(p['gains']>p['losses'] for p in primary),
        paired=primary[-1]['p']<.05,integrity=not any(a['lost_or_new_wrong'] for a in audits),
        null_clean=not any(a['noise_accepts'] for a in audits))
    return dict(screen_pass=all(checks.values()),checks=checks,arm=audits[0],x86=audits[1],report=r)
if __name__=='__main__':
    print(json.dumps(gate(*sys.argv[1:]),sort_keys=True,indent=2))
