"""Offline 300S terminal trial when frozen replay stops before its last window."""
from pathlib import Path
import sys
import tempfile

import length783
import trace784
from order794 import check, instrument, variant


def terminal(core,soft,p,base):
    """No reference payload, acceptance flag or future soft value in the trial."""
    bits,actions,end=base
    if end<0 or actions:
        return bits,None
    fed=(len(bits)+34)//180
    if fed<2 or fed>=12:
        return bits,None
    i=fed-2
    u=[v for row in soft[:fed] for v in core.combine(list(zip(p,row,strict=True)))]
    core.require(core.decode(u)==bits,'unmodified prefix')
    pairs=core.window(soft[i],soft[i+1],p)
    cost,hits=core.optima(pairs)
    lo,hi=min(hits,key=lambda x:(x[1]-x[0],x))
    if hi-lo<90:
        return bits,None
    alt=core.decode(u[:-720]+core.combine(pairs,lo,hi))
    boundary=8*(180*i//8)
    prior=len(core.changes(alt[:boundary],bits[:boundary]))
    eligible=not prior and core.marker(alt)==end and alt[:end]!=bits[:end]
    return (alt if eligible else bits),(i,lo,hi,cost,prior,core.marker(alt),int(eligible))


def measure(core,t,b,h,d):
    result=check(core,t,b,h,d)
    p,=d['perm']
    soft=[[r[i] for i in p] for r in d['stream_soft'][:12]]
    base=core.replay(soft,p)
    alt,action=terminal(core,soft,p,base)
    ref=trace784.unpack(t)
    def errors(bits):
        return core.changes(bits[:len(ref)],ref)
    before=errors(base[0])
    after=errors(alt)
    wrong=[i for i,_,l,r,ok,_ in d['release'] if ok and any(8*l<=j<8*r for j in after)]
    assert len(before)==result[9][0] and base[2]==result[9][2]
    assert d['release'][9][1]==11 and alt[:1616]==base[0][:1616]
    return (result[:5],result[7:10],action,len(after),len(after-before),core.marker(alt),wrong)


def capture(root,core,seed,sigma):
    generate=variant(trace784.capture,'randbytes(240)','randbytes(240)[:239]')
    return generate(root,seed,core.signals,shift=182400,sigma=sigma)


def run(root,core):
    for seed,sigma in [(7950201,900),(7950202,900),(7960201,900),(7960202,9000)]:
        for label,t,b,h,d in capture(root,core,seed,sigma):
            print(seed,label,*measure(core,t,b,h,d),flush=True)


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
