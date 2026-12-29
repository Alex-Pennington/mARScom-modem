"""One-byte boundary challenge for the frozen 300S marker-first replay."""
from pathlib import Path
import inspect
import sys
import tempfile

import length783
import trace784
from late786 import instrument
from trace784 import unpack


def variant(fn,old,new):
    # Only local, pin-checked source. Keep the production and study files intact.
    src=inspect.getsource(fn)
    assert src.count(old)==1
    ns=dict(fn.__globals__)
    exec(src.replace(old,new),ns)
    return ns[fn.__name__]


def capture(root,core,seed,n):
    assert n in (239,240)
    generate=variant(trace784.capture,'randbytes(240)',f'randbytes(240)[:{n}]')
    return generate(root,seed,core.signals)


def check(core,truth,pair,h,d):
    p,=d['perm']
    assert sorted(p)==list(range(720))
    rows=d['release']
    assert bytes(sum(d['record'],[]))==pair[1]
    assert len(rows)==int(h['blocks']) and all(x[4] for x in rows)==int(h['blocks_pass'])
    for i,(b,fed,left,right,ok,last) in enumerate(rows):
        assert b==i and last==(i==len(rows)-1)
        assert left==180*i//8 and right==min(180*(i+1)//8,len(pair[1]))
        if i<9:
            assert fed==i+2
            assert d['stream_pre'][fed-1][8*left:8*right]==unpack(pair[1][left:right])
    soft=[[row[i] for i in p] for row in d['stream_soft'][:12]]
    assert [core.combine(list(zip(p,row))) for row in soft]==d['stream_in'][:12]
    assert len(soft) in (11,12)
    stock=d['stream_pre'][len(soft)-1]
    assert core.decode(sum(d['stream_in'][:12],[]))==stock
    ref=unpack(truth)
    assert len(stock)>=len(ref)+32 and stock[:len(ref)]==unpack(pair[1][:len(truth)])
    replay=core.replay
    if len(soft)==11:
        # Require termination with a real marker before any call for missing data.
        assert core.marker(stock)>=0
        replay=variant(replay,'len(soft)==12','len(soft)==11')
    alt,actions,end=replay(soft,p)
    assert all(i==9 for i,*_ in actions)
    assert alt[:1616]==stock[:1616]
    def errors(bits):
        return core.changes(bits[:len(ref)],ref)
    def bad(bits):
        wrong=errors(bits)
        return [i for i,_,l,r,ok,_ in rows if ok and any(8*l<=j<8*r for j in wrong)]
    def trial(bits):
        return (len(errors(bits)),len(errors(bits)-errors(stock)),core.marker(bits),bad(bits))
    pairs=core.window(soft[9],soft[10],p)
    cost,hits=core.optima(pairs)
    lo,hi=min(hits,key=lambda t:(t[1]-t[0],t))
    u=sum(d['stream_in'][:9],[])+core.combine(pairs,lo,hi)
    early=core.decode(u)
    assert len(early)==1946
    prior=len(core.changes(early[:1616],stock[:1616]))
    candidate=core.decode(u+sum(d['stream_in'][11:12],[]))
    return (h['whole_ok'],len(pair[0]),len(errors(unpack(pair[0]))),h['stream_ok'],
            len(pair[1]),rows[9:],core.marker(d['stream_pre'][10]),trial(stock),
            actions,trial(alt),(lo,hi,cost,prior,core.marker(early)),trial(candidate))


def run(root,core):
    for seed in (7940201,7940202):
        for n in (239,240):
            for label,truth,pair,h,d in capture(root,core,seed,n):
                print(seed,n,label,*check(core,truth,pair,h,d),flush=True)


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
