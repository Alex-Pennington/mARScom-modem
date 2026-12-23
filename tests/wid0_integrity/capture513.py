# SPDX-License-Identifier: GPL-3.0-or-later
"""Collect paired fresh filtered nulls at two locked positions.
Use the cached synthetic grids to verify samples and noise identities.
"""
from null512 import Path, sub, shutil, subprocess, Grid, np, os, target
from contextlib import chdir

first = (*target, 4)
second = (5122009, 5121098, 5123001, 8, 8)
third = (5122057, 5121052, 5123002, 3, 6)
weak = [(5101117, 5100033, 5102001, -1, 6), (5107175, 5106014, 5108003, -1, 6)]
root = Path('capture513')

def grid(t):
    with chdir('trace512' if t in (second, third) else '.'):
        return Grid(t, t[-1])

def build():
    shutil.copytree('null512', root, ignore=shutil.ignore_patterns('*.private','probe','b2','b4','check'))
    h = root / 'm110d/appd_walsh.h'
    s = sub(h.read_text(), 'if(idx>=4 && idx<=6){', 'if(idx==std::atoi(std::getenv("BLOCK513"))){')
    h.write_text(sub(s, 'path="null512/"', 'path="capture513/"'))
    b = root / 'bench.cpp'
    b.write_text(sub(b.read_text(), 'i?5120000+i:', 'i?5130000+i:'))
    subprocess.run(['g++','-O2','-std=c++17','-pthread','-Icapture513','-DM110D_WALSH_FING_THR=2.0',
                    'capture513/bench.cpp','-o','capture513/probe'],check=True)

def nulls(z):
    v = np.fromfile(root/f'{z.key[-1]}.private','c16').reshape(15,z.count)
    assert np.max(abs(v[0]-z.y[1]))<1e-11 and np.max(abs(v[1]-z.y[3]))<1e-11
    assert np.max(abs(v[0]-v[1]-v[2]))<1e-10
    return v[3:]

def capture(t,expected):
    seed,fade,noise,snr,i = t
    env = {k:v for k,v in os.environ.items() if not k.endswith(('479','510','511','512','513'))}
    env.update(FADE479=str(fade),NOISE479=str(noise),BLOCK513=str(i),SHADOW479='1')
    p = subprocess.run(['capture513/probe',str(seed),'short',str(snr),'-75','-20','.5','-6',
                        '300','2700','single','0'],env=env,capture_output=True,text=True,check=True,timeout=180)
    ref,data = p.stdout.splitlines()
    a = data.split(' ')
    assert a[1:5]==['1','1','1','360'] and len(ref)==len(a[-1])==90
    assert (int(ref,16)^int(a[-1],16)).bit_count()==expected
    print(t,nulls(grid(t)).shape,flush=True)

if __name__=='__main__':
    build()
    capture(second,27)
    capture(first,34)
