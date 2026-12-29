"""Forward minimum cost through either value of a fixed late information bit."""
from pathlib import Path
import sys
import tempfile

import length783
from late786 import capture, instrument
from trace784 import unpack


def margins(core,u,k,ref):
    # Resolve all paths from state zero, leaving the ending state unconstrained.
    inf=10**9
    scores=[[0]+[inf]*63]
    out=[]
    assert len(u)>=4320 and k+35<1980
    for i in range(2160):
        a,b=u[2*i:2*i+2]
        if i==k:
            scores.append(scores[0][:])
        for tag,prev in enumerate(scores):
            new=[inf]*64
            for s,t,x,y,v in core.EDGES:
                if prev[s]==inf or (i==k and v!=tag):
                    continue
                z=prev[s]+a*x+b*y
                if z<new[t]:
                    new[t]=z
            scores[tag]=new
        if i+1 in (k+35,1980,2160):
            out.append(min(scores[1-ref])-min(scores[ref]))
    return out


def best_paths(core,u):
    # Retain the entire survivor at block boundaries for diagnostics.
    inf=10**9
    scores=[0]+[inf]*63
    words=[0]*64
    for i in range(2160):
        a,b=u[2*i:2*i+2]
        new,paths=[inf]*64,[0]*64
        for s,t,x,y,v in core.EDGES:
            if scores[s]==inf:
                continue
            z=scores[s]+a*x+b*y
            if z<new[t]:
                new[t],paths[t]=z,(words[s]<<1)|v
        scores,words=new,paths
        if i+1 in (1980,2160):
            value=words[scores.index(min(scores))]
            yield [(value>>j)&1 for j in range(i,-1,-1)]


def inspect(core,truth,pair,h,d):
    ref=unpack(truth)
    obs=[]
    for u,native,payload in [(d['file_in'][-1],d['file_pre'][-1],pair[0]),
                             (sum(d['stream_in'][:12],[]),d['stream_pre'][11],pair[1])]:
        assert core.decode(u[:4320])==native[:2126]
        assert native[:1920]==unpack(payload[:240])
        paths=list(best_paths(core,u))
        before=core.changes(native[:1920],ref)
        for k in (1835,1850):
            z=margins(core,u,k,ref[k])
            wrong=int(native[k]!=ref[k])
            assert z[0]==0 or (z[0]<0)==bool(wrong)
            obs.append((wrong,*z))
            for path,cost in zip(paths,z[1:]):
                assert cost==0 or (path[k]!=ref[k])==(cost<0)
        for path in paths:
            after=core.changes(path[:1920],ref)
            obs.append((len(after),len(after-before),len(core.changes(path[:1800],native[:1800])),
                        core.marker(path)))
    return h['whole_ok'],h['stream_ok'],*obs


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
