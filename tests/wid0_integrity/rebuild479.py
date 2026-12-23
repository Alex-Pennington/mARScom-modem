# SPDX-License-Identifier: GPL-3.0-or-later
"""Regenerate the two selected channels for the matched noise draws from noise479.
Use model479's shadow instrumentation. Track absent observations separately.
Labels are stock, EOM bit, measured delay, quality, alternate wins, stock
block errors, nearest refined/union, refined/union choice errors, words ahead.
No actual receiver override is added. Keep raw payloads private."""
from model479 import subprocess,os,json,ThreadPoolExecutor,fixture,score

def run(case):
    seed,fade,noise=case
    t=[seed,-1,-75,-20,.5,-6,300,2700,'single','10']
    env=dict(os.environ,FADE479=str(fade),NOISE479=str(noise),INDEX479='6',SHADOW479='1')
    p=subprocess.run(['model479/probe',str(seed),'short',*map(str,t[1:])],env=env,
                     capture_output=True,text=True,check=True,timeout=240)
    ref,a,b=p.stdout.splitlines()
    assert ref==fixture(seed) and a.startswith('1 ') and b.startswith('0 ')
    assert a.split()[1:6]==b.split()[1:6] and a.split()[-1]==b.split()[-1]
    arms=[]
    for l in (b,a):
        *meta,data=l.split(' ')
        arms.append([*map(int,meta[1:]),data])
    result=[seed,noise,score([t,ref,arms])[0],arms[0][3]]
    mode=None
    for l in p.stderr.splitlines():
        if l.startswith('mode '):
            _,mode,d,q,alt=l.split()
        elif l.startswith('union ') and mode=='1':
            r=list(map(json.loads,l.split()[1:]))
            assert r[0]==6 and r[1:3]==[1536,1536]
            result.extend([int(d),float(q),int(alt),r[8],r[6],min(r[5],r[6],r[8]),r[9],r[10],r[12]])
    assert len(result) in (4,13)
    return result

if __name__=='__main__':
    cases=[(seed,fade,n) for seed,fade in [(4793027,4790011),(4793058,4791001)]
           for n in range(4794001,4794009)]
    with ThreadPoolExecutor(3) as pool:
        for row in pool.map(run,cases):print(json.dumps(row),flush=True)
