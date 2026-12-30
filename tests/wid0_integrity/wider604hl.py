# SPDX-License-Identifier: GPL-3.0-or-later
"""All eligible shared rivals on four previously inspected observations."""
from fractions import Fraction
from pathlib import Path
from tempfile import TemporaryDirectory
from within604hk import (PRIOR,indices,exact_bound,choices,replay,edits,distance,
                         rake,h,np,EPS,path)
from agreement604gq import build,closed
from force604gk import signs

WEIGHTS=np.array([1,48,19])
EXTRA={4902794:(4,16,[1043,1047,1165],[2,4,4]),
       4904735:(9,19,[551,640,920],[0,7,4])}


def strict(exe,w,soft):
    """Certify the decision under a small shift away from and toward w."""
    flip=1e-5*signs(h.labels(w))
    low,high=closed(exe,np.stack((soft-flip,soft+flip)))==w
    assert np.all(~low|high)
    ties=0
    for idx in zip(*np.nonzero(low!=high)):
        gap=path(w,soft[idx].ravel())[1]
        low[idx]=gap>EPS
        ties+=int(abs(gap)<=EPS)
    return low,ties


def measure(exe,r,w):
    t,opts,c,corr,used,raw=r
    ranks=indices(opts,w)
    values=[]
    for i in ranks:
        a=opts[i][0]
        soft=np.stack([rake(z,used,h.labels(x)).reshape(40,2)
                       for x in [a]+edits(a) for z in (corr,raw)])
        values.append(soft.reshape(41,2,40,2))
    wins,ties=strict(exe,w,np.stack(values))
    assert wins[:,0,:].all()
    return wins[:,1:,:].all(axis=2).sum(axis=1).tolist(),ties


def collect(seed,r,exe,recheck=False):
    if seed not in PRIOR:
        return []
    t,opts,c,corr,used,raw=r
    assert len(opts)==1536
    first={}
    for i,(a,x,y) in enumerate(opts):
        if x==y:
            first.setdefault(x,i)
    assert first.keys()==c.keys()
    keep={t:PRIOR[seed][0],choices(t,c)[1]:PRIOR[seed][1]}
    if seed in EXTRA:
        x=opts[EXTRA[seed][2][0]][1]
        assert x not in keep
        keep[x]=EXTRA[seed]
    for w,(n,d,where,counts) in keep.items():
        assert (c[w],distance(t,w),indices(opts,w))==(n,d,where)
        if recheck:
            assert measure(exe,r,w)==(counts,0)
    rows=[]
    for w in sorted((x for x in c if x!=t and c[x]>=4),key=first.get):
        if w in keep:
            counts,ties=keep[w][-1],0
        else:
            counts,ties=measure(exe,r,w)
        rows.append((seed,first[w],c[w],distance(t,w),*counts,ties,int(w in keep)))
    print(seed,'rivals',len(rows),'new',sum(row[-1]==0 for row in rows),flush=True)
    return rows


def matrix(rows):
    return np.array([PRIOR[s][0][-1] for s in rows[:,0]])-rows[:,4:7]


def sensitivity(rows):
    M=matrix(rows)
    # Bound one favorable +1 to any coordinate of any one difference row.
    # The three upper-bound rows use different signals, so a single change
    # to one correct-word count can affect at most one of these rows.
    select=[]
    for s,i in ((4902794,12),(4808102,0),(4904735,218)):
        row,=M[(rows[:,0]==s)&(rows[:,1]==i)]
        select.append(row)
    weights=np.array([151,19,162])
    avg=weights@np.asarray(select)
    np.testing.assert_array_equal(avg,[-272]*3)
    upper=Fraction(int(max(avg)+max(weights)),int(sum(weights)))
    assert upper==Fraction(-55,166)
    print('common upper bound after one favorable count change',upper)
    subset=rows[:,0]==4808102
    sub=M[subset]
    ids=rows[subset,1]
    assert set(ids[sub[:,2]==0])=={0,4}
    for i,expected in ((0,Fraction(5,9)),(4,Fraction(1,5))):
        changed=sub.copy()
        changed[ids==i,2]+=1
        assert changed[:,2].min()==0
        w,v,gaps,limit=exact_bound(changed)
        assert limit==expected
        print('one fewer third recurrence at',i,'weights',*w,'signal optimum',limit)


def analyze(rows):
    rows=np.array(rows,dtype=int)
    assert rows.shape==(62,9) and rows[:,8].sum()==6
    assert len(set(map(tuple,rows[:,:2])))==len(rows)
    M=matrix(rows)
    fixed=M@WEIGHTS
    assert fixed[rows[:,8]==1].min()==37
    assert (int((fixed>0).sum()),int((fixed==0).sum()),int((fixed<0).sum()))==(57,0,5)
    assert not rows[:,7].any()
    assert sorted([*r[:7],n] for r,n in zip(rows,fixed) if n<=0)==[
        [4808102,4,127,16,7,14,15,-129],[4904735,0,283,27,5,9,9,-143],
        [4904735,23,24,18,3,10,2,-56],[4904735,160,13,20,6,10,5,-116],
        [4904735,218,7,26,7,6,17,-153]]
    sensitivity(rows)
    print('edit ties',rows[:,7].sum(),'rank wins ties losses',
          (fixed>0).sum(),(fixed==0).sum(),(fixed<0).sum())
    for seed in PRIOR:
        mask=rows[:,0]==seed
        print(seed,'lowest numerator',fixed[mask].min())
    for r,m in zip(rows[fixed<=0],fixed[fixed<=0]):
        print('nonwin',r.tolist(),m)
    w,v,gaps,value=exact_bound(M)
    print('optimum',value,'weights',*w)
    for row,a,delta in zip(rows,v,M):
        if a:
            print('upper bound',a,row.tolist(),delta.tolist())
    assert value==Fraction(-68,83)
    # A different choice of weights for this signal cannot give strict wins.
    sub=M[rows[:,0]==4808102]
    a,b=[M[(rows[:,0]==4808102)&(rows[:,1]==i)] for i in (0,4)]
    assert a.shape==b.shape==(1,3)
    np.testing.assert_array_equal(3*a+b,[[-18,0,0]])
    assert sub[:,2].min()==0
    print('per-signal optima',[(s,exact_bound(M[rows[:,0]==s])[-1]) for s in PRIOR])
    return value


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    entries=[]
    with TemporaryDirectory() as tmp:
        exe=Path(tmp)/'closed'
        build(exe)
        replay(lambda s,r:entries.extend(collect(s,r,exe,True)))
    analyze(entries)
