# SPDX-License-Identifier: GPL-3.0-or-later
"""Persistence of the 1390 effect after the immediate 695 comparison."""
from remove1102 import Path,sys,inputs,winners,differences
from transitions1098 import observe


def trace(v,truth):
    ref = winners(v)
    x = v.copy()
    x[1390] = 0
    h = winners(x)
    assert ref[:695]==h[:695]
    released,end,_ = observe(x,1920)
    assert all(b==(h[i+34]>>i)&1 for i,b in enumerate(released))
    assert all(b==(h[-1]>>i)&1 for i,b in enumerate(end))
    assert len(h)==len(ref)
    result = []
    for i in (649,660):
        wrong = [j for j in range(695,len(h)) if ((h[j]^truth)>>i)&1]
        first = next((j for j in range(695,len(h)) if not ((h[j]^truth)>>i)&1),None)
        result.append((first,wrong[-1] if wrong else None,len(wrong)))
    events = [j for j in range(695,len(h)) if (ref[j]^h[j])&((1<<661)-1)]
    positions = sorted({i for j in events for i in differences(ref[j],h[j],661)})
    return result,(len(events),events[:1],events[-1:],positions),len(differences(h[-1],truth,1920)),len(differences(ref[-1],h[-1],1920))


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    for seed,site,v,truth in inputs(Path(sys.argv[1])):
        print(seed,site,*trace(v,truth),flush=True)
