# SPDX-License-Identifier: GPL-3.0-or-later
"""Fixed EOM 360, block 8 first/refined disagreement only. Require
the three timing estimates within one native sample, then unanimous
unique whole-waveform winners across independently generated lists.
Test four disjoint single-path signals and their null controls. Require
an exact gain and no loss, new wrong, increased errors or null delivery."""
from list514 import search
from common514 import common,smooth
from cross514 import shift,predict,samples,pair,cached,np
from short513 import src,Path,fixture,subprocess
from timing514 import os,root
from types import SimpleNamespace
from time import thread_time

def geometry():
    z=cached(pair[0])
    return SimpleNamespace(**{k:getattr(z,k) for k in ('count','skip','g','lo','hi','bank')})

def decide(z,n):
    bank=shift(z)
    t,est=predict(z,n,bank)
    if max(est.values())-min(est.values())>1:
        return 'timing',None
    winners=[]
    for k in est.values():
        x=[]
        for i in (7,8,9):
            ti,v,_=samples(n,i)
            x.extend(common(z,bank(ti-(t-k+(i-8)*5120)),v))
        g=smooth(z,np.array(x))
        bits,_,s=search(bank(k)*g,samples(n,8)[1])
        if (s==s.max()).sum()!=1:return 'tie',None
        winners.append(np.roll(bits[s.argmax()],6))
    if not np.all(np.array(winners)==winners[0]):return 'split',None
    return 'agree',np.packbits(winners[0]).tobytes().hex()

def jobs():
    s=src.replace('4791001','5135113').replace('5100001','5141001').replace('5100128','5141128')
    s=s.replace('6*5120','8*5120')
    (root/'profile.cpp').write_text(s)
    subprocess.run(['g++','-O2','-std=c++17','-Itiming514','timing514/profile.cpp',
                    '-o','timing514/profile'],check=True)
    fades=[int(l.split()[0]) for l in subprocess.check_output(['timing514/profile'],text=True).splitlines()]
    seeds=[s for s in range(5142001,5143001) if len(fixture(s))==90][:4]
    assert len(fades)==len(seeds)==4
    return [(seed,fades[i],5143001+i,mode) for i,seed in enumerate(seeds) for mode in ('single','null')]

def test(z,t):
    seed,fade,n,mode=t
    env={k:v for k,v in os.environ.items() if not k.endswith(('479','510','511','512','513','514'))}
    env.update(FADE479=str(fade),NOISE479=str(n))
    def run(probe):
        p=subprocess.run([probe,str(seed),'short','3','-75','-20','.5','-6','300','2700',mode,'0'],
                         env=env,capture_output=True,text=True,check=True,timeout=180)
        ref,data=p.stdout.splitlines()
        assert ref==fixture(seed)
        a=data.split(' ')
        rows=[l.split()[:5] for l in p.stderr.splitlines() if l.startswith('word ')]
        return (a[1:9],a[-1],rows),int(a[9])
    base,cpu=run('replay512/probe')
    hdr,data,rows=base
    cost=0
    elapsed=0.
    out=data
    label='skip'
    if mode=='null' and hdr[2]=='1':
        print(t,'REJECT null acceptance',cpu,flush=True)
        return
    if hdr[:4]==['1','1','1','360'] and len(data)==90:
        row,=[r for r in rows if r[1]=='8']
        if float(row[2])>=.25 and int(row[4]):
            alt,cost=run('timing514/probe')
            assert alt==base
            begin=thread_time()
            label,repl=decide(z,n)
            elapsed=thread_time()-begin
            if repl is not None:out=data[:80]+repl
    def errors(d):
        if hdr[2]!='1':return 'missing'
        if hdr[:4]!=['1','1','1','360'] or len(d)!=90:return 'wrong length or ID'
        return (int(d,16)^int(fixture(seed),16)).bit_count()
    print(t,label,errors(data),errors(out),cpu,cost,round(elapsed,4),flush=True)

if __name__=='__main__':
    z=geometry()
    for n in pair:
        label,w=decide(z,n)
        print(n,label,w==fixture(5136108)[80:],flush=True)
        assert (label=='agree' and w==fixture(5136108)[80:]) if n==pair[0] else w is None
    for t in jobs():test(z,t)
