"""Held-out higher-noise check of late 300S copy ablations."""
from pathlib import Path
import sys
import tempfile

import length783
from copies789 import audit
from late786 import capture, inspect, instrument
from trace784 import unpack


def measure(core,truth,pair,h,d):
    stock=inspect(core,truth,pair,h,d)
    evidence=audit(core,truth,pair,h,d)
    assert stock[6]==evidence[0]
    assert all(i==9 for i,*_ in stock[3])
    lo,hi=evidence[3][0][:2]
    p,=d['perm']
    pairs=core.window(*[[row[i] for i in p] for row in d['stream_soft'][9:11]],p)
    repaired=core.combine(pairs,lo,hi)
    ablations=[]
    for group,outcome in zip((2,1),evidence[4]):
        u=sum(d['stream_in'][:11],[])
        for i,value in enumerate(repaired):
            j=4*(i//2)+i%2
            if sum(lo<=pairs[k][0]<hi for k in (j,j+2))==group:
                u[3240+i]=value
        early=core.decode(u)
        prior=core.changes(early[:1616],d['stream_pre'][10][:1616])
        alt=core.decode(u+d['stream_in'][11])
        assert early==alt[:1946]
        wrong=core.changes(alt[:1920],unpack(truth))
        assert len(wrong)==outcome[0] and core.marker(alt)==outcome[2]
        bad=[b for b,_,l,r,ok,_ in d['release'] if ok and any(8*l<=k<8*r for k in wrong)]
        ablations.append((len(prior),bad))
    common=sorted(set.intersection(*(core.changes(unpack(b[:240]),unpack(truth)) for b in pair)))
    return (h['whole_ok'],len(pair[0]),h['whole_eom'],
            len(core.changes(unpack(pair[0][:240]),unpack(truth))),*stock,*evidence,ablations,len(common),common[:1])


def run(root,core):
    for seed in (7900201,7900202):
        for label,truth,pair,h,d in capture(root,seed,core.signals,sigma=9000):
            print(seed,label,*measure(core,truth,pair,h,d),flush=True)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    with tempfile.TemporaryDirectory() as tmp:
        root=Path(tmp)
        length783.build(Path(sys.argv[1]).resolve(),Path(sys.argv[2]).resolve(),root)
        instrument(root)
        sys.path.insert(0,tmp)
        import core
        run(root,core)
