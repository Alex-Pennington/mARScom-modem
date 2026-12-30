# SPDX-License-Identifier: GPL-3.0-or-later
"""Test the fixed 1099 error pattern against constrained prefix minima."""
from prefix1099 import Path,sys,inputs,forced,path_cost

RIVAL = (649,651,655,656,659,660,661,665,668,673,674,677,682,684,685,686,687,
         688,689,692,694)


def extensions(v,word):
    prefix = word & ((1<<695)-1)
    cost = path_cost(v,prefix,694)
    return cost,tuple(path_cost(v,prefix|(b<<695),695)-cost for b in (0,1))


def compare(v,truth):
    v = v[:1392]
    assert len(v)==1392
    rival = truth^sum(1<<j for j in RIVAL)
    paths = [extensions(v,w) for w in (truth,rival)]
    result = {}
    for i in (649,660):
        bit = (truth>>i)&1
        a,b = list(forced(v,i))[-2:]
        excess = []
        for k,(base,inc) in enumerate(paths):
            j = bit^k
            excess.append((base-a[j],base+min(inc)-b[j]))
        assert all(min(pair)>=0 for pair in excess)
        result[i] = excess
    return paths[1][0]-paths[0][0],[p[1] for p in paths],result


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    for seed,site,v,truth in inputs(Path(sys.argv[1])):
        print(seed,site,'bit695',(truth>>695)&1,*compare(v,truth),flush=True)
