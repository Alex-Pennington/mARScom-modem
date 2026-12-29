# SPDX-License-Identifier: GPL-3.0-or-later
"""Frozen synthetic fixtures and public local reproduction, with no export dependency."""
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

REPRO = {
    'mask6': (4804433,8,-75,-20,.5,-6,2350,'dual',61),
    'mask7': (4804433,8,-75,-20,.5,-6,2350,'dual',71),
    'control1': (4806238,-3,75,20,1,0,2350,'dual',1),
    'control2': (4804272,-3,75,20,.5,0,2700,'dual',1),
    'control3': (4901698,-3,75,20,1,0,2700,'dual',2),
    'control4': (4905129,-3,-75,-20,2,6,2350,'dual',2),
}


def cases():
    yield 'smoke',(29126400,30,0,0,1,0,2700,'single',1)
    yield from REPRO.items()
    for i in range(24):
        seed = 29126401+i
        for tag,snr in [('low',-3),('high',8),('null',-3)]:
            yield f'{tag}-{seed}',(seed,snr,75 if i%2 else -75,20 if i%2 else -20,
                (.5,1,2)[i%3],(-6,0,6)[(i//3)%3],(2350,2700)[(i//2)%2],
                'null' if tag=='null' else 'dual',1+(i//4)%2)


def args(row):
    seed,snr,fo,ppm,lag,db,hi,kind,order = row
    return list(map(str,(seed,'short',snr,fo,ppm,lag,db,300,hi,kind,'both',order)))


def check(exe):
    with TemporaryDirectory() as d:
        for name,row in cases():
            if name!='smoke' and name not in REPRO:
                break
            raw = subprocess.check_output([exe,*args(row),Path(d)/'wave'],text=True)
            truth,a,b = raw.splitlines()
            def grade(line,index):
                fields = line.split()
                assert fields[:4]==[str(index),'1','1','1']
                assert int(fields[4])==4*len(truth) and len(fields[9])==len(truth)
                return (int(truth,16)^int(fields[9],16)).bit_count()
            pair = grade(a,0),grade(b,1)
            assert pair=={'mask7':(17,0),'control2':(24,24),'control4':(27,0)}.get(name,(0,0))
            if name=='control2':
                assert a.split()[9]==b.split()[9]
            print(name,pair,len(truth)*4,flush=True)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    check(Path(sys.argv[1]).resolve())
