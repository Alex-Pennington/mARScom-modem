# SPDX-License-Identifier: GPL-3.0-or-later
"""Test the draw-order prediction on disjoint, already summarized cells.
Use the one +8 dB cell with two ARM non-exacts, and the only cell with an
x86 wrong delivery. Counts were public before selecting these controls.
"""
from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory
from order523 import root, design, run, score, compare

controls = [
    ('aarch64',[8,-75,-20,0.5,0,300,2700,'dual'],dict(EEE=6,MMM=1,WWW=1)),
    ('x86_64',[8,75,20,1,0,300,2350,'dual'],dict(EEE=7,WWW=1))
]


def audit():
    for arch,cell,expected in controls:
        rows=[t for t in design(arch) if t[1:9]==cell and t[0]<5000000]
        assert len(rows)==8
        counts={1:Counter(),2:Counter()}
        with TemporaryDirectory(dir=root) as folder:
            path=Path(folder)/'audio'
            for t in rows:
                for order in counts:
                    _,row,_=run(t,order,path)
                    counts[order][score(row)]+=1
        prediction=1 if arch=='aarch64' else 2
        print(arch,[t[0] for t in rows],counts,'predicted matches',
              counts[prediction]==expected,'opposite matches',
              counts[3-prediction]==expected,flush=True)


if __name__=='__main__':
    audit()
    for i,mode in enumerate(['null','null','single','single','dual','dual']):
        k=1 if i%2==0 else -1
        t=[5230001+i,-3,75*k,20*k,2,0,450,2550,mode,'01' if k==1 else '10']
        values=compare(t)
        if mode=='null':
            assert values[0]==values[1]==values[2]
            assert score(values[0][1])=='MMM'
