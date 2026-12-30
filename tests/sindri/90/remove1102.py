# SPDX-License-Identifier: GPL-3.0-or-later
"""Test necessity of coded observation 1390 at the 695 transition."""
from competitor1101 import Path,sys,inputs,RIVAL,path_cost,constrained,forced
from prefix1099 import winners,differences


def evaluate(v,truth,mask):
    v = list(v[:1392])
    old = winners(v)
    v[1390] = 0
    h = winners(v)
    assert old[:695]==h[:695]
    # Minimize both possible extensions again after removing the observation.
    def cost(delta):
        prefix = (truth^delta)&((1<<695)-1)
        return min(path_cost(v,prefix|(b<<695),695) for b in (0,1))
    older,newer = cost(sum(1<<i for i in RIVAL)),cost(mask)
    fixed = min(older,newer)
    results = []
    for i in (649,660):
        bit = (truth>>i)&1
        costs = list(forced(v,i))[-1]
        c,n,_ = constrained(v,i,bit)
        w,m,_ = constrained(v,i,1-bit)
        assert c==costs[bit] and w==costs[1-bit] and fixed>=w
        assert path_cost(v,h[-1],695)==min(c,w)
        results.append((w-c,n,m,fixed-w))
    return newer-older,results,differences(old[-1],h[-1],661),differences(h[-1],truth,661)


def report(folder):
    mask = None
    for seed,site,v,truth in inputs(folder):
        if mask is None:
            assert (seed,site)==(9680101,None)
            mask = (winners(v[:1392])[-1]^truth)&((1<<695)-1)
        print(seed,site,*evaluate(v,truth,mask),flush=True)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    report(Path(sys.argv[1]))
