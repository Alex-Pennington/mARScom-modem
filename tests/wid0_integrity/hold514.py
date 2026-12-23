# SPDX-License-Identifier: GPL-3.0-or-later
"""Small replication with same frozen guard and new fade pool centered
on 5141021. Four matched +3 dB singles and four filtered nulls."""
from guard514 import src,root,subprocess,fixture,geometry,test

def jobs():
    s=src.replace('4791001','5141021').replace('5100001','5144001').replace('5100128','5144128')
    s=s.replace('6*5120','8*5120')
    (root/'hold.cpp').write_text(s)
    subprocess.run(['g++','-O2','-std=c++17','-Itiming514','timing514/hold.cpp',
                    '-o','timing514/hold'],check=True)
    fades=[int(l.split()[0]) for l in subprocess.check_output(['timing514/hold'],text=True).splitlines()]
    seeds=[s for s in range(5145001,5146001) if len(fixture(s))==90][:4]
    assert len(fades)==len(seeds)==4
    return [(seed,fades[i],5146001+i,mode) for i,seed in enumerate(seeds) for mode in ('single','null')]

if __name__=='__main__':
    z=geometry()
    for t in jobs():test(z,t)
