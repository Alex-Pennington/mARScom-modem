"""Block 10 versus surrounding reliability values. Noncausal diagnostic."""
from pathlib import Path
import sys
import tempfile

import length783
from margin791 import best_paths, capture, instrument, margins, unpack


def inspect(core,truth,pair,h,d):
    f=d['file_in'][-1][:4320]
    s=sum(d['stream_in'][:12],[])
    ref=unpack(truth)
    assert len(s)==len(f)==4320
    assert core.decode(f)==d['file_pre'][-1][:2126]
    stock=core.decode(s)
    assert stock==d['stream_pre'][11] and stock[:1920]==unpack(pair[1][:240])
    assert core.decode(f)[:1920]==unpack(pair[0][:240])
    before=core.changes(stock[:1920],ref)
    def score(bits):
        after=core.changes(bits[:1920],ref)
        return (len(after),len(after-before),len(core.changes(stock[:1800],bits[:1800])),
                core.marker(bits))
    def paths(u):
        return [core.decode(u),*best_paths(core,u)]
    block=range(3600,3960)
    reverse=[i for i in block if f[i]*s[i]<0]
    zero=[i for i in block if (f[i]==0)!=(s[i]==0)]
    mag=[i for i in block if f[i]*s[i]>0 and f[i]!=s[i]]
    assert len(mag)+len(reverse)+len(zero)==len(core.changes(f[3600:3960],s[3600:3960]))
    def swap(a,b,indices):
        u=a[:]
        for i in indices:
            u[i]=b[i]
        return u
    inside=swap(s,f,block)
    outside=swap(f,s,block)
    arms=[s,inside,outside,f]
    results=[paths(u) for u in arms]
    magnitude=paths(swap(s,f,mag))
    for a,b in [(results[0],results[2]),(results[1],results[3]),(magnitude,results[1])]:
        for x,y in zip(a,b,strict=True):
            assert x[:1952]==y[:1952]
    return (h['stream_ok'],len(mag),reverse,zero,len(core.changes(outside,s)),
            [list(map(score,v)) for v in results],list(map(score,magnitude)) if zero or reverse else None,
            [margins(core,u,1850,ref[1850]) for u in arms])


def run(root,core):
    for seed in (7900201,7900202):
        for label,truth,pair,h,d in capture(root,seed,core.signals,sigma=9000):
            print(seed,label,*inspect(core,truth,pair,h,d),flush=True)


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
