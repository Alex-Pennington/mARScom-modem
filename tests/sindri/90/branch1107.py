# SPDX-License-Identifier: GPL-3.0-or-later
"""Isolate the one-step contribution of the replacement 655 predecessor."""
from competitor1101 import Path,sys,inputs,forced,constrained,path_cost,split


def paths(v,truth):
    ref = list(forced(v,655))[-1]
    c = (truth>>655)&1
    result = []
    for b in (c,1-c):
        low,n,path = constrained(v,655,b)
        assert low==ref[b]==path_cost(v,path,len(v)//2-1)
        result.append((low,n,path))
    return result


def check(v,truth):
    v = v[:1384]
    (_,_,_),(prior,n,old) = paths(v[:-2],truth)
    (ok,_,_),(cost,m,incoming) = paths(v,truth)
    assert n==m==1
    penalty = path_cost(v,incoming,690)-prior
    other = min((path_cost(v,old|(bit<<691),691),old|(bit<<691)) for bit in (0,1))
    delta = [(i,d) for i,d in split(v,other[1],incoming) if i>=1382]
    assert sum(d for _,d in delta)-penalty==other[0]-cost
    print('penalty',penalty,'branch',delta,'gap',cost-ok)
    assert not delta or delta==[(1383,134)]
    # Match the informative site on the control even without a change of path.
    for i in (1383,):
        x = v.copy()
        x[i] = 0
        (a,k,_),(b,l,w) = paths(x,truth)
        match = 'old' if (w^old)&((1<<691)-1)==0 else (
            'incoming' if (w^incoming)&((1<<691)-1)==0 else 'other')
        print('remove',i,'gap',b-a,'changes',a-ok,b-cost,'counts',k,l,'wrong',match)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    for seed,site,v,truth in inputs(Path(sys.argv[1])):
        print(seed,site,flush=True)
        check(v,truth)
