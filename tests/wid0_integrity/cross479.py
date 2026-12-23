# SPDX-License-Identifier: GPL-3.0-or-later
"""Selected-seed mechanism audit only. Hold payload and SNR fixed, cross
the fading seed with the additive noise draw. Disable none of the receiver gates.
Reject invariance if the same wrong block is not selected across noise draws."""
from four479 import Path,shutil,subprocess,sub,fixture,score,ThreadPoolExecutor
import os

def build():
    root=Path('cross479')
    shutil.copytree('four479',root)
    h=root/'channel/appe_channel.h'
    s=sub(h.read_text(),'Rng rng(c.seed, 1);','Rng rng(std::stoull(std::getenv("NOISE479")), 1);')
    s=sub(s,'Rng rng(c.seed, 100 + pi);','Rng rng(std::stoull(std::getenv("FADE479")), 100 + pi);')
    h.write_text(s)
    subprocess.run(['g++','-O2','-std=c++17','-pthread','-Icross479','-DM110D_WALSH_FING_THR=2.0',
                    'cross479/bench.cpp','-o','cross479/probe'],check=True)

def run(pair):
    fade,noise=pair
    t=[4790011,-1,-75,-20,.5,-6,300,2700,'single','01']
    env=dict(os.environ,FADE479=str(fade),NOISE479=str(noise))
    env.pop('SHADOW479',None)
    p=subprocess.run(['cross479/probe',str(t[0]),'short',*map(str,t[1:])],env=env,
                     capture_output=True,text=True,check=True,timeout=240)
    ref,*lines=p.stdout.splitlines()
    assert ref==fixture(t[0]) and ''.join(x[0] for x in lines)=='01'
    arms=[]
    for x in lines:
        *meta,data=x.split(' ')
        arms.append([*map(int,meta[1:]),data])
    words=[int(a[-1][60:70],16)^int(ref[60:70],16) if len(a[-1])>=70 else None for a in arms]
    active=any(l.startswith('check 6 ') for l in p.stderr.splitlines())
    return pair,score([t,ref,arms])[:2],active,words

if __name__=='__main__':
    build()
    grid=[(f,n) for f in (4790011,4791001) for n in (4790011,4792001,4792002,4792003)]
    with ThreadPoolExecutor(4) as pool:
        rows=list(pool.map(run,grid))
    key=rows[0][-1][1]
    assert rows[0][1:3]==('WW',True) and [x.bit_count() for x in rows[0][-1]]==[16,23]
    for pair,out,active,words in rows:
        print(pair,out,active,[x.bit_count() if x is not None else None for x in words],
              'same wrong word',words[1]==key)
