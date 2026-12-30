# SPDX-License-Identifier: GPL-3.0-or-later
"""Can the transmitted center label strictly win under any complex scalar?"""
from symbols604ge import np,h,decode,matched,report


def interior(z,j):
    # Positive barycentric coordinates prove strict interior. Reject degenerate
    # triangles and near-boundary cases rather than claiming either strict sign.
    v=np.delete(z,j)-z[j]
    size=max(abs(v))
    if not np.isfinite(size) or size==0:
        raise ValueError('invalid center observations')
    v=v/size
    A=np.array([v.real,v.imag,np.ones(3)])
    if abs(np.linalg.det(A))<1e-10:
        raise ValueError('degenerate rival triangle')
    b=np.linalg.solve(A,[0.,0.,1.])
    if min(abs(b))<1e-10 or min(abs(v))<1e-10:
        raise ValueError('ambiguous boundary')
    assert abs(b.sum()-1)<1e-9 and abs(v@b)<1e-9
    # Independent check. The three vectors can all project strictly
    # negatively exactly when they lie in an open semicircle.
    a=np.sort(np.angle(v))
    gaps=np.diff(np.r_[a,a[0]+2*np.pi])
    k=int(gaps.argmax())
    if abs(gaps[k]-np.pi)<1e-10:
        raise ValueError('ambiguous angular test')
    inside=bool(min(b)>0)
    assert inside==bool(gaps[k]<np.pi)
    if not inside:
        direction=np.exp(1j*(a[k]+gaps[k]/2))
        assert max((v*direction.conjugate()).real)<0
    return inside


def assess(z,labels):
    return np.array([interior(row,int(j)) for row,j in zip(z,labels,strict=True)])


def evaluate(seed,record):
    target,options,shared,corr,used,raw=record
    labels=h.labels(target)
    inside=assess(corr[:,7],labels)
    np.testing.assert_array_equal(inside,assess(raw[:,7],labels))
    print(seed,'interior',int(inside.sum()),'quarters',inside.reshape(4,10).sum(axis=1).tolist())
    idx=np.flatnonzero(inside)
    expected={4801966:[17,33],4808288:[22,33,35]}
    assert idx.tolist()==expected.get(seed,[])
    if not len(idx):
        return
    center=np.zeros_like(used)
    center[:,7]=1
    print('positions',idx.tolist(),'selections',
          [(np.flatnonzero(used[i])-7).tolist() for i in idx])
    for name,z in [('native',corr),('flat',raw)]:
        for arm,mask in [('center',center),('stock',used)]:
            q=matched(z,mask,labels)
            ahead=[int(sum(q[i]>q[i,labels[i]])) for i in idx]
            if seed==4801966:
                assert ahead==[1,1] and np.all(used[idx]==center[idx])
            elif arm=='stock':
                assert ahead==[0,0,0] and all(sum(q[i]==q[i,labels[i]])==1 for i in idx)
            else:
                assert min(ahead)>0
            print(name,arm,'ahead',ahead)
    if seed!=4801966:
        return
    wrong=decode(target,corr,used)
    assert wrong==decode(target,raw,used) and wrong!=target
    rival=h.labels(wrong)
    mismatch=labels!=rival
    block=np.arange(40)//10==1
    for name,z in [('native',corr),('flat',raw)]:
        scores=matched(z,center,labels)
        margin=scores[np.arange(40),labels]-scores[np.arange(40),rival]
        beaten=scores[np.arange(40),labels]<scores.max(axis=1)
        assert np.all(beaten[inside])
        for subset in [block,~block]:
            print(name,int(subset.sum()),'truth beaten',int(sum(beaten&subset)),
                  'differ',int(sum(mismatch&subset)),'interior',int(sum(inside&subset)),
                  'differ interior',int(sum(mismatch&inside&subset)),
                  'behind rival',int(sum((margin<0)&subset)),'margins in/out',
                  float(margin[subset&inside].sum()),float(margin[subset&~inside].sum()))


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    report(evaluate)
