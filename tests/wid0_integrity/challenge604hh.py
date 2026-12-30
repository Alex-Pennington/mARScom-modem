# SPDX-License-Identifier: GPL-3.0-or-later
"""Falsify same-word stability by source-ordered counterexample search."""
from recur604hg import sources,path,rake,h,edits,distance,EPS,classify
from spectral604hd import FRESH as PANEL,fy

FRESH=PANEL[::2]


def firsts(opts,excluded):
    seen=set(excluded)
    for i,(training,x,y) in enumerate(opts):
        if x==y and x not in seen:
            seen.add(x)
            yield i,training,x


def search(rows,trial):
    for n,(i,training,x) in enumerate(rows,1):
        base=trial(x,training)
        assert min(base)>EPS
        pairs=[trial(x,e) for e in edits(training)]
        count=classify(pairs)
        if count[2]:
            pos=next(j for j,d in enumerate(pairs) if min(d)>EPS)
            return n,i,x,base,count,pos,pairs[pos],max(map(min,pairs))
    return None


def evaluate(seed,r):
    if seed not in (4800326,4903911):
        return
    t,opts,shared,corr,used,raw=r
    excluded={w for arm,i,w in sources(seed,r) if arm=='shared'}
    rows=list(firsts(opts,excluded))
    assert len(rows)==len(shared)-1 and t not in {w for i,a,w in rows}
    def trial(x,training):
        return tuple(path(x,rake(z,used,h.labels(training)))[1] for z in (corr,raw))
    result=search(rows,trial)
    print(seed,'available',len(rows))
    if result is None:
        print('no counterexample')
        return
    n,i,x,base,count,pos,pair,best=result
    print('checked',n,'index',i,'errors',distance(t,x),'shared votes',shared[x],
          'base',base,'recurrences and ties',count,'first bit',pos,'gaps',pair,
          'best common gap',best,flush=True)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    # Reconstruct only the two observations that have other shared words.
    if len(fy.f.a.sys.argv)>1:
        raise ValueError('use the embedded panel')
    f=fy.f
    patch=f.a.patch.object
    raw=h.OBS.replace('C603','Flat').replace('=corr[i]','=raw604fr[i]')
    with patch(h,'OBS',h.OBS+raw),patch(f,'extract',fy.dual),patch(f,'WRONG',{v[0] for _,v in FRESH}):
        f.run({},FRESH,evaluate)
