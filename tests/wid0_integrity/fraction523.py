# SPDX-License-Identifier: GPL-3.0-or-later
"""Test linear template interpolation at the measured preamble lag.
Supply preamble523 stdout on stdin. Inputs stay private."""
import sys
import ast
from tempfile import TemporaryDirectory
from pathlib import Path
import numpy as np
from lag523 import work, run, target, held
from predictive_panel import jobs


def audit(t,order,line):
    estimate=ast.literal_eval(line.split(' peaks ')[1].split(" ['edit")[0])[0][2]
    with TemporaryDirectory(dir=work) as d:
        path=Path(d)/'audio'
        digest,row,events=run(t,order,path,exe=work/'probe')
        assert digest[:16]==line.split()[1]
        assert sum(e.startswith('edit ') for e in events)==1
        lag=int(events[0].split()[2])
        count,*settings=map(int,next(e for e in events if e.startswith('size ')).split()[1:])
        raw=np.fromfile(str(path)+'.grid',np.complex128).reshape(18,count)
    y=raw[5]
    templates=np.stack([raw[:4],raw[[7,8,12,13]],raw[14:]]).reshape(3,2,2,count).transpose(0,1,3,2)
    def margin(offset):
        pair=templates[1]+abs(offset)*(templates[2 if offset>=0 else 0]-templates[1])
        errors=[held(x,x,y,*settings) for x in pair]
        return (errors[0]-errors[1]).sum()
    assert abs(margin(0)-float(events[0].split()[6]))<1e-11
    assert abs(estimate-lag)<1
    print(t[0],estimate,'measured integer, interpolated, next integer',
          margin(0),margin(estimate-lag),margin(1),flush=True)


if __name__=='__main__':
    rows={int(x.split()[0]):x for x in sys.stdin}
    audit(target,1,rows[4806902])
    audit(next(t for t in jobs() if t[0]==4701004),0,rows[4701004])
