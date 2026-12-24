# SPDX-License-Identifier: GPL-3.0-or-later
"""Conditional sensitivity with the same fade and payload. Never pool
these eight draws with independent bursts or the study's primary cases."""
import os
import subprocess
import shutil
from agree523 import trial, check, target, change
from pathlib import Path

work=Path('conditional523')


def build():
    work.mkdir(mode=0o700)
    for d in ('channel','m110d'):
        shutil.copytree(trial/d,work/d)
    h=work/'channel/appe_channel.h'
    h.write_text(change(h.read_text(),'Rng rng(c.seed, 1);',
                        'Rng rng(std::stoull(std::getenv("SYNTH_NOISE523")), 1);'))
    shutil.copyfile(trial/'bench.cpp',work/'bench.cpp')
    subprocess.run(['g++','-std=c++17','-O2','-static','-ffp-contract=off',
                    '-pthread',f'-I{work}','-DM110D_WALSH_FING_THR=2.0',
                    work/'bench.cpp','-o',work/'probe'],check=True)


if __name__=='__main__':
    if not work.exists():
        build()
    import agree523
    agree523.trial=work
    for seed in [target[0],*range(5230201,5230209)]:
        os.environ['SYNTH_NOISE523']=str(seed)
        print('noise',seed,end=' ')
        check(target,1)
