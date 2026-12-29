"""Separate repeat-sum clipping, uncapped magnitudes and zero changes."""
from pathlib import Path
import sys
import tempfile

import length783
from margin791 import best_paths, capture, instrument, margins, unpack


def parts(core,d):
    p,=d['perm']
    assert sorted(p)==list(range(720))
    f=d['file_in'][-1][:4320]
    s=sum(d['stream_in'][:12],[])
    def raw(row,u):
        y=[row[i] for i in p]
        sums=[y[j]+y[j+2] for i in range(0,720,4) for j in (i,i+1)]
        assert [core.limit(x,127) for x in sums]==u[3600:3960]
        return sums
    fs=raw(d['file_soft'][-1][7200:7920],f)
    ss=raw(d['stream_soft'][10],s)
    groups=[[],[],[]]
    for i,(x,y) in enumerate(zip(fs,ss,strict=True)):
        j=i+3600
        if f[j]==s[j]:
            continue
        assert x*y>=0
        g=2 if not x*y else int(max(abs(x),abs(y))<=127)
        groups[g].append(j)
    return s,f,groups


def swap(s,f,indices):
    result=s[:]
    for j in indices:
        result[j]=f[j]
    return result


def inspect(core,truth,pair,h,d):
    ref=unpack(truth)
    s,f,groups=parts(core,d)
    assert core.decode(f)==d['file_pre'][-1][:2126]
    stock=core.decode(s)
    assert stock==d['stream_pre'][11] and stock[:1920]==unpack(pair[1][:240])
    assert core.decode(f)[:1920]==unpack(pair[0][:240])
    before=core.changes(stock[:1920],ref)
    def paths(u):
        return [core.decode(u),*best_paths(core,u)]
    full=swap(s,f,sum(groups,[]))
    assert full==s[:3600]+f[3600:3960]+s[3960:]
    target=paths(full)
    def score(a,b):
        after=core.changes(a[:1920],ref)
        return (len(after),len(after-before),len(core.changes(a[:1800],stock[:1800])),
                core.marker(a),len(core.changes(a[:1952],b[:1952])))
    def arm(u):
        result=[score(a,b) for a,b in zip(paths(u),target,strict=True)]
        return result,margins(core,u,1850,ref[1850])
    return (int(h['stream_ok']),list(map(len,groups)),
            [arm(u) for u in (s,*(swap(s,f,g) for g in groups),full,f)])


CASES=[(7900201,9000),(7900202,9000),(7850202,900),(7860201,900)]


def run(root,core):
    for seed,sigma in CASES:
        for label,truth,pair,h,d in capture(root,seed,core.signals,sigma=sigma):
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
