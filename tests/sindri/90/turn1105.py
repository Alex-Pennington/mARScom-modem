# SPDX-License-Identifier: GPL-3.0-or-later
"""Audit the collateral lag-36 error at bit 655 with independent path costs."""
from competitor1101 import Path,sys,inputs,winners,forced,constrained,path_cost,differences


def trace(v,truth):
    h = winners(v[:1390])
    costs = list(forced(v[:1384],655))
    bit = (truth>>655)&1
    for j in (689,690,691):
        pair = costs[j-655]
        n = []
        for value in (bit,1-bit):
            c,k,path = constrained(v[:2*j+2],655,value)
            assert c==pair[value]==path_cost(v,path,j)
            n.append(k)
        assert min(pair)==path_cost(v,h[j],j)==pair[(h[j]>>655)&1]
        print(j,pair[1-bit]-pair[bit],n,'errors',differences(h[j],truth,661),
              'vs 683',differences(h[j],h[683],684),
              'vs 694',differences(h[j],h[694],j+1))


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    for seed,site,v,truth in inputs(Path(sys.argv[1])):
        print(seed,site,flush=True)
        trace(v,truth)
