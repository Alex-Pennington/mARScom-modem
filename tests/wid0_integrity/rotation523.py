# SPDX-License-Identifier: GPL-3.0-or-later
"""Local sensitivity only. Perturb existing noise along 3 independent
directions, paired signs. Keep the original fade, SNR and payload."""
from pathlib import Path
import os
import shutil
import subprocess
import agree523
from agree523 import target, trial, change

work=Path('rotation523')


def build():
    work.mkdir(mode=0o700)
    for d in ('channel','m110d'):
        shutil.copytree(trial/d,work/d)
    h=work/'channel/appe_channel.h'
    h.write_text(change(h.read_text(),'for (auto& s : y) s += sd * rng.normal();',r'''
        Rng direction(std::stoull(std::getenv("DIRECTION523")),1);
        double b=std::stod(std::getenv("WEIGHT523"));
        double a=std::sqrt(1-b*b);
        for(auto& s:y){
            double old=rng.normal();
            double extra=direction.normal();
            s+=sd*(a*old+b*extra);
        }'''))
    shutil.copyfile(trial/'bench.cpp',work/'bench.cpp')
    subprocess.run(['g++','-std=c++17','-O2','-static','-ffp-contract=off',
                    '-pthread',f'-I{work}','-DM110D_WALSH_FING_THR=2.0',
                    work/'bench.cpp','-o',work/'probe'],check=True)


if __name__=='__main__':
    if not work.exists():
        build()
    agree523.trial=work
    for seed in range(5230301,5230304):
        for b in (-0.1,0.1):
            os.environ.update(DIRECTION523=str(seed),WEIGHT523=str(b))
            print(seed,b,end=' ')
            agree523.check(target,1)
