# SPDX-License-Identifier: GPL-3.0-or-later
"""Within-signal feasibility on fixed 604hj inputs. No receiver changes."""
from fractions import Fraction
from earlier604hj import choices,indices,edits,classify,h,rake,path,distance,EPS
from blend604ha import bound,np
from frames604fy import f,dual,KNOWN,FRESH

# From earlier604hj-results.md, keyed by seed, shared votes and error count.
# Also require the same ordered source indices as in that replay.
PRIOR={
    4902794:[(560,0,[375,759,1128],[12,14,29]),(194,16,[366,675,1080],[21,17,19])],
    4808102:[(113,0,[337,727,1095],[22,11,15]),(660,23,[389,779,1149],[33,10,15])],
    4904698:[(1016,0,[394,813,1179],[31,27,21]),(94,22,[343,675,1092],[4,12,7])],
    4904735:[(82,0,[295,765,1213],[15,7,6]),(350,23,[592,872,1170],[7,6,7])],
}


def leaders(scores):
    if not scores or not np.isfinite(list(scores.values())).all():
        raise ValueError('need finite scores')
    best=max(scores.values())
    return sorted(x for x,s in scores.items() if best-s<=EPS)


def count(w,r):
    t,opts,c,corr,used,raw=r
    def trial(train):
        return tuple(path(w,rake(z,used,h.labels(train)))[1] for z in (corr,raw))
    counts=[]
    for i in indices(opts,w):
        train=opts[i][0]
        assert min(trial(train))>EPS
        a,b,n,ties=classify([trial(x) for x in edits(train)])
        assert ties==0
        counts.append(n)
    return counts


def evaluate(seed,r,recheck=False):
    t,opts,c,corr,used,raw=r
    if seed not in PRIOR:
        return []
    target,modal=choices(t,c)
    assert target==t and min(c[t],c[modal])>=4
    counts={}
    for w,(votes,errors,where,prior) in zip((t,modal),PRIOR[seed]):
        assert (c[w],distance(t,w),indices(opts,w))==(votes,errors,where)
        if recheck:
            assert count(w,r)==prior
        counts[w]=prior
    rivals=sorted(w for w in c if w!=t and c[w]>=4)
    arms={modal:['votes']}
    for view,z in [('native',corr),('flat',raw)]:
        for w in leaders({w:h.score(w,z,used).sum() for w in rivals}):
            arms.setdefault(w,[]).append(view)
    print(seed,'eligible rivals',len(rivals),'below four',len(c)-1-len(rivals),
          'unselected eligible',len(rivals)-len(arms))
    rows=[]
    for w,kinds in arms.items():
        if w not in counts:
            counts[w]=count(w,r)
        row=np.subtract(counts[t],counts[w])
        print(seed,kinds,distance(t,w),c[w],indices(opts,w),counts[w],row.tolist(),flush=True)
        rows.append(row)
    return rows


def exact_bound(matrix):
    mat=np.asarray(matrix)
    if mat.ndim!=2 or not mat.size or not np.issubdtype(mat.dtype,np.integer):
        raise ValueError('need nonempty integer counts')
    w,v,lo,hi=bound(mat)
    def rational(x):
        q=[Fraction(float(a)).limit_denominator(1000000) for a in x]
        assert min(q)>=0 and sum(q)==1
        return np.array(q,dtype=object)
    w,v=rational(w),rational(v)
    margins=mat@w
    limit=max(v@mat)
    assert min(margins)==limit and abs(float(limit)-lo)<1e-7
    return w,v,margins,limit


def finish(rows):
    w,v,gaps,limit=exact_bound(rows)
    print('weights',*w,'row weights',*v,'gaps',*gaps,'optimum',limit)
    print('nonwins',sum(float(x)<=EPS for x in gaps),
          'ties',sum(abs(float(x))<=EPS for x in gaps))


def replay(callback):
    panel=[(k,a) for k,a in KNOWN+FRESH if a[0] in PRIOR]
    assert {a[0] for _,a in panel}==set(PRIOR)
    patch=f.a.patch.object
    raw=h.OBS.replace('C603','Flat').replace('=corr[i]','=raw604fr[i]')
    with patch(h,'OBS',h.OBS+raw),patch(f,'extract',dual),patch(f,'WRONG',set(PRIOR)):
        f.run({},panel,callback)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    rows=[]
    replay(lambda seed,r:rows.extend(evaluate(seed,r,True)))
    finish(rows)
