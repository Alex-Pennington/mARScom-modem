"""Probe the frozen 300S minimum width 100 ms later, without retuning."""
from pathlib import Path
import sys
import tempfile

import length783
from late786 import capture, inspect, instrument
from trace784 import unpack


def measure(core,truth,pair,h,d):
    result=inspect(core,truth,pair,h,d)
    assert not any(i<9 for i,*_ in result[3])
    p,=d['perm']
    left,right=([row[i] for i in p] for row in d['stream_soft'][9:11])
    pairs=core.window(left,right,p)
    cost,hits=core.optima(pairs)
    lo,hi=min(hits,key=lambda x:(x[1]-x[0],x))
    assert result[3]==[] if hi-lo<90 else result[3][0][:4]==(9,lo,hi,cost)
    # Inspect the unconstrained optimum as a counterfactual only.
    u=sum(d['stream_in'][:9],[])+core.combine(pairs,lo,hi)
    bits=core.decode(u)
    assert len(bits)==1946 and core.marker(d['stream_pre'][10])==-1
    delta=core.changes(bits,d['stream_pre'][10])
    trial=core.decode(u+d['stream_in'][11])
    ref=unpack(truth)
    wrong=core.changes(trial[:1920],ref)
    before=core.changes(d['stream_pre'][11][:1920],ref)
    return (h['whole_ok'],len(core.changes(unpack(pair[0][:240]),ref)),*result,
            cost,len(hits),lo,hi,hi-lo,len(delta),sum(i<1616 for i in delta),
            len(wrong),len(wrong-before),core.marker(trial))


def run(root,core):
    for seed in (7870201,7870202):
        for label,truth,pair,h,d in capture(root,seed,core.signals,shift=192000):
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
