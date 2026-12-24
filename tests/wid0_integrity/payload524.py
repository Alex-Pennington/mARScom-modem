# SPDX-License-Identifier: GPL-3.0-or-later
"""Conditional control. Hold original channel seed and 17-byte length.
Change only the payload stream. The simulator still normalizes noise by power.
The paired replay reads the same audio and uses the same payload stream."""
from pathlib import Path
import subprocess
import shutil
import os
import pair524
from order523 import change, target


def build(source,work):
    work.mkdir(mode=0o700)
    for d in ('m110d','channel'):
        shutil.copytree(source/d,work/d)
    bench=change((source/'bench.cpp').read_text(),'    std::string payload;',r'''
    appe::Rng alternative(std::stoull(std::getenv("PAYLOAD524")),13);
    alternative.uniform();
    if(size!=17)std::abort();
    std::string payload;''')
    bench=change(bench,'32+int(rng.uniform()*95)','32+int(alternative.uniform()*95)')
    (work/'bench.cpp').write_text(bench)
    subprocess.run(['g++','-std=c++17','-O2','-static','-ffp-contract=off',
                    '-pthread',f'-I{work}','-DM110D_WALSH_FING_THR=2.0',
                    work/'bench.cpp','-o',work/'probe'],check=True)


if __name__=='__main__':
    import fit524
    root,trial=Path('payload524-a'),Path('payload524-b')
    for source,work in [(pair524.root,root),(pair524.trial,trial)]:
        if not (work/'probe').exists():
            build(source,work)
    pair524.root=fit524.root=root
    pair524.trial=trial
    for seed in [target[0],*range(5240201,5240207)]:
        os.environ['PAYLOAD524']=str(seed)
        print('payload',seed,end=' ')
        pair524.paired(target,1)
        if seed==target[0]:
            assert (root/f'{seed}.events').read_bytes()==(Path('capture524')/f'{seed}.events').read_bytes()
