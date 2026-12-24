# SPDX-License-Identifier: GPL-3.0-or-later
"""Can the existing preamble alone resolve the one-sample ambiguity?
Use the native profile and the closest local peak to zero within +/-2,
then subtract fractional peak positions before rounding to samples."""
from order523 import root, run, target, change
from predictive_panel import jobs
from pathlib import Path
from tempfile import TemporaryDirectory
import shutil
import subprocess
import math
import numpy as np

work=Path('preamble523')


def build():
    work.mkdir(mode=0o700)
    for d in ('m110d','channel'):
        shutil.copytree(root/d,work/d)
    shutil.copyfile(root/'bench.cpp',work/'bench.cpp')
    h=work/'m110d/appd_rx.h'
    h.write_text(change(h.read_text(),'        return path_delay;',r'''
        if(path_delay){
            auto log=[&](long id,const auto& values){
                std::fprintf(stderr,"peaks %ld %d",id,path_delay);
                for(double a:values)std::fprintf(stderr," %.17g",a);
                std::fprintf(stderr,"\n");
            };
            log(-1,profile);
            for(const long sf:recovery_frames_){
                std::vector<double> frame;
                for(int j=-radius;j<=radius;j++)
                    frame.push_back(corr_at(spos(sf)+j,fixed_chips_));
                log(sf,frame);
            }
        }
        return path_delay;'''))
    subprocess.run(['g++','-std=c++17','-O2','-static','-ffp-contract=off',
                    '-pthread',f'-I{work}','-DM110D_WALSH_FING_THR=2.0',
                    work/'bench.cpp','-o',work/'probe'],check=True)


def peaks(profile,delay):
    center=len(profile)//2
    def refine(k):
        l,m,r=profile[center+k-1:center+k+2]
        if m<=max(l,r):
            return None
        return k+0.5*(l-r)/(l-2*m+r)
    a=next((refine(k) for k in (0,-1,1,-2,2) if refine(k) is not None),None)
    b=refine(delay)
    if a is None or b is None:
        return None
    return a,b,b-a


def inspect(t,order):
    with TemporaryDirectory(dir=work) as d:
        digest,row,events=run([*t[:-1],'1'],order,Path(d)/'audio',exe=work/'probe')
    values=[e.split() for e in events if e.startswith('peaks ')]
    edits=[e for e in events if e.startswith('edit ')]
    assert values[0][1]=='-1' and len(values)>1
    profiles=np.array([list(map(float,e[3:])) for e in values])
    np.testing.assert_allclose(profiles[0],profiles[1:].mean(0),rtol=0,atol=1e-12)
    delay=int(values[0][2])
    seq=[peaks(profile,delay) for profile in profiles]
    lag=None if seq[0] is None else int(math.copysign(math.floor(abs(seq[0][2])+.5),delay))
    print(t[0],digest[:16],delay,'estimated',lag,'peaks',
          [None if a is None else np.round(a,4).tolist() for a in seq],edits,flush=True)


if __name__=='__main__':
    if not work.exists():
        build()
    inspect(target,1)
    old={t[0]:t for t in jobs()}
    for seed in [4700083,4700096,4701004,4700182,4700202,4700784,4700985,4701030]:
        inspect(old[seed],0)
