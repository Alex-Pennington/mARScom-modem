# SPDX-License-Identifier: GPL-3.0-or-later
"""Targeted follow-up on four disagreements or incomplete repairs.
Use the same private grid format as grid510, select specific blocks.
No additional paths. Check exact outputs against uninstrumented arms."""
from grid510 import Path,sub,shutil,subprocess,ThreadPoolExecutor,Grid,np,json,os
from cross510 import fixture

def build():
    root=Path('auditshift510')
    shutil.copytree('grid510',root,ignore=shutil.ignore_patterns('private'))
    h=root/'m110d/appd_walsh.h'
    s=sub(h.read_text(),'if(idx==6 || (idx==0 && std::getenv("ZERO510"))){',
          'if(idx==std::atoi(std::getenv("BLOCK510"))){')
    h.write_text(s)
    subprocess.run(['g++','-O2','-std=c++17','-pthread','-Iauditshift510','-DM110D_WALSH_FING_THR=2.0',
                    'auditshift510/bench.cpp','-o','auditshift510/probe'],check=True)

def inspect(t):
    seed,fade,n,snr,id=t
    def arm(shadow):
        env={k:v for k,v in os.environ.items() if not k.endswith(('479','510'))}
        env.update(FADE479=str(fade),NOISE479=str(n),BLOCK510=str(id))
        if shadow:env['SHADOW479']='1'
        p=subprocess.run(['auditshift510/probe',str(seed),'short',str(snr),'-75','-20','.5','-6',
                          '300','2700','single','0'],env=env,capture_output=True,text=True,check=True,timeout=240)
        ref,data=p.stdout.splitlines()
        assert ref==fixture(seed)
        a=data.split(' ')
        return a[1:6]+a[-1:],[l.split()[1:] for l in p.stderr.splitlines() if l.startswith('word ')],p.stderr
    a,b,_=arm(False)
    u,v,trace=arm(True)
    assert (a,b)==(u,v) and u[2:4]==['1','360'] and trace.count('extra ')==1
    z=Grid(t,id)
    results=[]
    for r in (4,12):
        sc=np.stack([z.scores(r,j,j) for j in range(3)])
        results.append([z.summary(x) for x in [*sc,sc.mean(0)]])
    return [t,[w for w in v if int(w[-1])],z.N,int(z.errors[:-1].min()),results]

jobs=[(5107189,5106089,5108004,8,5),(5112113,5106103,5108001,8,4),
      (5112060,5106103,5108001,8,4),(5107032,5106103,5113003,8,4)]
if __name__=='__main__':
    build()
    with ThreadPoolExecutor(2) as pool:
        for row in pool.map(inspect,jobs):print(json.dumps(row),flush=True)
