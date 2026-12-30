# SPDX-License-Identifier: GPL-3.0-or-later
"""Compare every payload bit before and after the selected 1383 erasure."""
from competitor1101 import Path,sys,inputs,winners,differences
from lag1104 import observe


def releases(v):
    h = winners(v)
    a,b,_ = observe(v,1920)
    assert len(a)==len(b)==1920
    out = [sum(((h[i+lag]>>i)&1)<<i for i in range(1920)) for lag in (34,36)]
    assert all(a[i]==(out[0]>>i)&1 and b[i]==(h[-1]>>i)&1 for i in range(1920))
    return [*out,h[-1]]


def change(old,new,t):
    a,b = (set(differences(x,t,1920)) for x in (old,new))
    assert a^b==set(differences(old,new,1920))
    return sorted(a-b),sorted(b-a),sorted(a&b)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    for seed,site,v,truth in inputs(Path(sys.argv[1])):
        x = v.copy()
        x[1383] = 0
        print(seed,site,*[change(a,b,truth) for a,b in zip(releases(v),releases(x))],flush=True)
