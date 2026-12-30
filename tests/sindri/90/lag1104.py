# SPDX-License-Identifier: GPL-3.0-or-later
"""Analyze two additional steps for every release on the 1103 inputs."""
from persist1103 import Path,sys,inputs,winners,observe


def paired(v,truth):
    h = winners(v)
    emitted,end,_ = observe(v,1920)
    assert len(h)>=1920+36 and len(emitted)==len(end)==1920
    sets = {key:[] for key in ('gain','loss','both','old_end','new_end')}
    for i in range(1920):
        a,b = ((h[i+k]>>i)&1 for k in (34,36))
        assert a==emitted[i] and end[i]==(h[-1]>>i)&1
        t = (truth>>i)&1
        if a!=b:
            sets['gain' if b==t else 'loss'].append(i)
        elif a!=t:
            sets['both'].append(i)
        for name,bit in [('old_end',a),('new_end',b)]:
            if bit!=end[i]:
                sets[name].append(i)
    return sets


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    for seed,site,v,truth in inputs(Path(sys.argv[1])):
        for erase in (False,True):
            x = v.copy()
            if erase:
                x[1390] = 0
            print(seed,site,erase,paired(x,truth),flush=True)
