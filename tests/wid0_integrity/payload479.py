# SPDX-License-Identifier: GPL-3.0-or-later
"""Conditional payload sensitivity only. First four new 45-byte payload seeds.
Compare both prior fades under the same standard-normal draw at -1 dB.
Do not count selected channels as independent validation. Report all outcomes."""
from cross479 import subprocess,os,score,fixture,ThreadPoolExecutor

def run(pair):
    seed,fade=pair
    env=dict(os.environ,FADE479=str(fade),NOISE479='4790011')
    env.pop('SHADOW479',None)
    t=[seed,-1,-75,-20,.5,-6,300,2700,'single','10']
    p=subprocess.run(['cross479/probe',str(seed),'short',*map(str,t[1:])],env=env,
                     capture_output=True,text=True,check=True,timeout=240)
    ref,exp,base=p.stdout.splitlines()
    assert ref==fixture(seed) and len(ref)==90 and exp.startswith('1 ') and base.startswith('0 ')
    arms=[]
    for l in [base,exp]:
        *meta,data=l.split(' ')
        arms.append([*map(int,meta[1:]),data])
    checks=[l.split()[1:5] for l in p.stderr.splitlines() if l.startswith('check ')]
    return seed,fade,score([t,ref,arms])[:2],[x[3] for x in arms],checks

if __name__=='__main__':
    seeds=[i for i in range(4793001,4794001) if len(fixture(i))==90][:4]
    assert len(seeds)==4 and len({fixture(i)[60:70] for i in seeds+[4790011]})==5
    with ThreadPoolExecutor(4) as pool:
        for row in pool.map(run,[(n,f) for n in seeds for f in (4790011,4791001)]):
            print(row,flush=True)
