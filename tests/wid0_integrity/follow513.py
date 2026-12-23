# SPDX-License-Identifier: GPL-3.0-or-later
"""Second check of the frozen split rule. Four disjoint fades with
new payloads and noise, +3 single, +8 dual, and +3 null."""
from short513 import src,Path,subprocess,fixture,panel

def jobs():
    s = src.replace('4791001','5121098').replace('5100001','5135001').replace('5100128','5135128')
    s = s.replace('6*5120','8*5120')
    Path('replay512/follow.cpp').write_text(s)
    subprocess.run(['g++','-O2','-std=c++17','-Ireplay512','replay512/follow.cpp','-o','replay512/follow'],check=True)
    fades = [int(l.split()[0]) for l in subprocess.check_output(['replay512/follow'],text=True).splitlines()]
    seeds = [s for s in range(5136001,5137001) if len(fixture(s))==90][:4]
    assert len(fades)==len(seeds)==4
    return [(s,fades[i],5137001+i,mode,snr) for i,s in enumerate(seeds)
            for mode,snr in [('single',3),('dual',8),('null',3)]]

if __name__=='__main__':
    panel(jobs())
