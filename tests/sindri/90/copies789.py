"""Locate repeated coded bits in the frozen optimum. Truth is for scoring only."""
from pathlib import Path
import sys
import tempfile

import length783
from late786 import capture, instrument
from trace784 import unpack


def audit(core,truth,pair,h,d):
    p,=d['perm']
    assert sorted(p)==list(range(720))
    left,right=([row[i] for i in p] for row in d['stream_soft'][9:11])
    pairs=core.window(left,right,p)
    combined=core.combine(pairs)
    assert combined==sum(d['stream_in'][9:11],[])
    cost,hits=core.optima(pairs)
    hits.sort(key=lambda x:(x[1]-x[0],x))
    # Logical inputs 1620..1979. Only score known data through EOM.
    signs=[]
    state=0
    for bit in unpack(truth+core.EOM):
        state,x,y=core.branches(state,bit)
        signs.extend((1-2*x,1-2*y))
    bits=d['stream_pre'][11]
    assert bits[:1920]==unpack(pair[1][:240])
    def counts(lo,hi):
        both=0
        groups=[[0,0,0] for _ in range(3)]
        for i,value in enumerate(combined):
            j=4*(i//2)+i%2
            n=sum(lo<=pairs[k][0]<hi for k in (j,j+2))
            both+=n==2
            t=3240+i
            if t<len(signs):
                z=value*signs[t]
                groups[n][0]+=1
                groups[n][1]+=z==0
                groups[n][2]+=z<0
        assert sum(g[0] for g in groups)==664
        return both,groups
    def isolate(lo,hi):
        # Diagnostic ablation on the same selected interval. No new selector.
        repaired=core.combine(pairs,lo,hi)
        def outcome(group):
            u=sum(d['stream_in'][:12],[])
            for i in range(len(combined)):
                j=4*(i//2)+i%2
                n=sum(lo<=pairs[k][0]<hi for k in (j,j+2))
                if n==group:
                    u[3240+i]=repaired[i]
            trial=core.decode(u)
            before=core.changes(bits[:1920],unpack(truth))
            after=core.changes(trial[:1920],unpack(truth))
            return len(after),len(after-before),core.marker(trial)
        return outcome(2),outcome(1)
    return (len(core.changes(bits[:1920],unpack(truth))),
            len(core.changes(bits[1920:1952],list(core.PATTERN))),
            cost,[(a,b,*counts(a,b)) for a,b in hits],isolate(*hits[0]))


def run(root,core):
    for group,shift in [(785,187200),(786,187200),(787,192000),(788,207360)]:
        for seed in (group*10000+201,group*10000+202):
            for label,truth,pair,h,d in capture(root,seed,core.signals,shift=shift):
                print(seed,label,*audit(core,truth,pair,h,d),flush=True)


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
