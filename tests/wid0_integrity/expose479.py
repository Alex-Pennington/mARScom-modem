# SPDX-License-Identifier: GPL-3.0-or-later
"""Trace the three changes from countcheck479. Force the block 6 list
comparison in shadow even above the quality threshold. Keep the actual
candidate payload unchanged. Reference scoring occurs after selection."""
from lock479 import subprocess,os,json,fixture,ThreadPoolExecutor

def trace(n):
    env={k:v for k,v in os.environ.items() if not k.endswith('479')}
    env.update(COUNT479='1',FADE479='4791001',NOISE479=str(n),INDEX479='6',SHADOW479='1')
    p=subprocess.run(['count479/probe','4793058','short','-1','-75','-20','.5','-6','300','2700','single','01'],
                     env=env,capture_output=True,text=True,check=True,timeout=180)
    ref,a,b=p.stdout.splitlines()
    assert ref==fixture(4793058) and a.split()[1:6]==b.split()[1:6] and a.split()[-1]==b.split()[-1]
    assert a.split()[3:5]==['1','360']
    errors=(int(a.split()[-1],16)^int(ref,16)).bit_count()
    assert errors=={4794008:0,4795009:18,4795012:23}[n]
    modes={}
    for l in p.stderr.splitlines():
        if l.startswith('mode '):
            _,mode,d,q,alt=l.split()
        if l.startswith('union '):
            r=list(map(json.loads,l.split()[1:]))
            assert r[0]==6 and r[8]==errors and r[1:3]==[1536,1536]
            modes[mode]=[r[5],r[6],r[9],r[10],r[12],round(r[15]-r[13],9)]
    assert '1' in modes
    return n,errors,int(d),float(q),int(alt),modes

if __name__=='__main__':
    with ThreadPoolExecutor(3) as pool:
        for row in pool.map(trace,[4794008,4795009,4795012]):print(json.dumps(row),flush=True)
