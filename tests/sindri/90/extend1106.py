# SPDX-License-Identifier: GPL-3.0-or-later
"""Test continuity of both bit-655 constrained winners from 690 to 691."""
from competitor1101 import Path,sys,inputs,forced,constrained,path_cost,differences


def compare(v,truth):
    v = v[:1384]
    ref = list(forced(v,655))[-2:]
    result = []
    for b in ((truth>>655)&1,1-((truth>>655)&1)):
        low,n,old = constrained(v[:-2],655,b)
        new,m,word = constrained(v,655,b)
        assert n==m==1
        assert low==ref[0][b]==path_cost(v,old,690)
        assert new==ref[1][b]==path_cost(v,word,691)
        inc = [path_cost(v,old|(k<<691),691)-low for k in (0,1)]
        excess = min(inc)+low-new
        changed = differences(old,word,691)
        assert excess>=0 and bool(changed)==(excess>0)
        result.append((inc,excess,changed))
    return result


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    for seed,site,v,truth in inputs(Path(sys.argv[1])):
        print(seed,site,*compare(v,truth),flush=True)
