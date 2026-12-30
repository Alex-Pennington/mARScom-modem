# SPDX-License-Identifier: GPL-3.0-or-later
"""Path support around selected 604hf sources. No reranking or output changes."""
from training604he import path,rake,h,score,edits,fresh,FRESH,EPS,distance
from expand604hf import gain,pools
from spectral604hd import decision,paired


def sources(seed,r):
    t,opts,shared,corr,used,raw=r
    if seed==4903911:
        w=opts[15][1]
        assert distance(t,w)==17
        union=set(pools(opts)['union'])|{t}
        for z in (corr,raw):
            assert decision({x:gain(x,z,used) for x in union})==w
        yield 'union',15,w
        word=paired([score(shared,z,used)[1] for z in (corr,raw)])
        assert word and distance(t,word)==22
    else:
        word=t
    i=next(i for i,(_,x,y) in enumerate(opts) if x==y==word)
    yield 'shared',i,word


def classify(pairs):
    outcomes=[set(i for i,d in enumerate(view) if d>EPS) for view in zip(*pairs)]
    a,b=outcomes
    ties=sum(any(abs(x)<=EPS for x in p) for p in pairs)
    return len(a),len(b),len(a&b),ties


def evaluate(seed,r):
    t,opts,shared,corr,used,raw=r
    for arm,i,w in sources(seed,r):
        training=opts[i][0]
        def trial(x):
            return [path(w,rake(z,used,h.labels(x))) for z in (corr,raw)]
        base=trial(training)
        assert tuple(v for v,d in base)==opts[i][1:]
        gaps=[d for v,d in base]
        pairs=[[d for v,d in trial(x)] for x in edits(training)]
        assert len(pairs)==40
        count=classify(pairs)
        print(seed,arm,'source',i,'errors',distance(t,w),
              'base',[round(d,6) for d in gaps],'recurrences and ties',count,
              'best common edit gap',round(max(map(min,pairs)),6),flush=True)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    fresh(evaluate)
