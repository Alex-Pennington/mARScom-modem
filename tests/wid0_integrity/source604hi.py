# SPDX-License-Identifier: GPL-3.0-or-later
"""Changing the source without changing the graded output word."""
from recur604hg import FRESH,fresh,edits,distance,path,h,rake,EPS,classify


def indices(opts,word):
    source=[i for i,(_,x,y) in enumerate(opts) if x==y==word]
    if len(source)<4:
        raise ValueError('need at least four shared sources')
    chosen=[source[k*len(source)//4] for k in (1,2,3)]
    assert source[0] not in chosen and len(set(chosen))==3
    return chosen


def selected(seed,t,opts):
    if seed!=4903911:
        yield t
    if seed in (4800326,4903911):
        i,n=(1,5) if seed==4800326 else (4,13)
        _,x,y=opts[i]
        assert x==y and distance(t,x)==n
        yield x


def evaluate(seed,r):
    t,opts,shared,corr,used,raw=r
    for w in selected(seed,t,opts):
        for rank,i in enumerate(indices(opts,w),1):
            def trial(training):
                return tuple(path(w,rake(z,used,h.labels(training)))[1] for z in (corr,raw))
            train=opts[i][0]
            assert min(trial(train))>EPS
            counts=classify([trial(x) for x in edits(train)])
            print(seed,'errors',distance(t,w),'votes',shared[w],'quarter',rank,
                  'index',i,'native flat paired ties',*counts,flush=True)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    fresh(evaluate)
