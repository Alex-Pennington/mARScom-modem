# SPDX-License-Identifier: GPL-3.0-or-later
"""Upper bound the available bit margin from stored fingers at three locations."""
from itertools import combinations
from extent604gm import classify,matched,soft_bits,h,signs,np,report
from third604gl import check

FRAMES=('native','flat')


def witnesses(target,soft):
    certs={}
    for k in (1,2,3):
        exact,_=classify(target,soft,list(combinations(range(40),k)),certs)
        if k<3:
            assert not exact
    return exact,sorted(certs)


def contributions(z,labels):
    i=np.arange(40)
    w=np.maximum(9-abs(i[:,None]-i),0)
    np.fill_diagonal(w,0)
    gain=(w@z[i,:,labels])/w.sum(axis=1)[:,None]
    return (z*gain.conj()[:,:,None]).real


def subsets(used):
    fixed=np.asarray(used,dtype=bool)
    free=np.flatnonzero(~fixed)
    result=np.broadcast_to(fixed,(1<<len(free),len(fixed))).copy()
    result[:,free]=((np.arange(len(result))[:,None]>>np.arange(len(free)))&1)!=0
    return result


def envelope(contrib,used,label):
    # Recompute max-log bits after summing the four label metrics for a mask.
    masks=subsets(used)
    vectors=soft_bits(masks@contrib)
    differences=signs(np.array(label))-signs(np.arange(4))
    scores=vectors@differences.T
    return scores[0],scores.max(axis=0)


def bound(target,obs,used,triples,rivals):
    t=h.labels(target)
    labels=np.stack([h.labels(w) for w in rivals])
    parts=contributions(obs,t)
    base=matched(obs,used,t)
    np.testing.assert_allclose((used[:,:,None]*parts).sum(axis=1),base,atol=1e-9,rtol=0)
    soft=soft_bits(base)
    diffs=signs(t)-signs(labels)
    original=(diffs*soft).sum(axis=2)
    gaps=original.sum(axis=1)
    ref=check(target,soft)
    np.testing.assert_allclose(gaps,[ref-check(w,soft) for w in rivals],atol=1e-8,rtol=0)
    assert max(gaps)<-1e-8
    improvement=np.zeros_like(original)
    sites=sorted(set().union(*triples))
    count=0
    for i in sites:
        stock,peak=envelope(parts[i],used[i],t[i])
        count+=1<<int(np.count_nonzero(used[i]==0))
        np.testing.assert_allclose(stock[labels[:,i]],original[:,i],atol=1e-9,rtol=0)
        improvement[:,i]=(peak-stock)[labels[:,i]]
    assert improvement.min()>=0
    maxima={}
    for triple in triples:
        optimistic=gaps+improvement[:,list(triple)].sum(axis=1)
        maxima[triple]=float(optimistic.min())
    print('sites',len(sites),'mask rows',count,'worst and best bounds',
          min(maxima.values()),max(maxima.values()),'best triple',max(maxima,key=maxima.get))
    return {p for p,g in maxima.items() if g>=-1e-8}


def evaluate(seed,record,lookup=None):
    if seed!=4801966:
        return
    target,_,_,corr,used,raw=record
    frames=[corr,raw]
    if lookup is None:
        lookup=[witnesses(target,soft_bits(matched(z,used,h.labels(target)))) for z in frames]
    triples=lookup[0][0]&lookup[1][0]
    assert len(triples)==67 and [len(a) for a,b in lookup]==[75,69]
    retained=[]
    for name,z,(exact,rivals) in zip(FRAMES,frames,lookup):
        print(name,'rivals',len(rivals))
        remain=bound(target,z,used,triples,rivals)
        retained.append(remain)
        print('unresolved',len(remain),sorted(remain)[:5])
    both=set.intersection(*retained)
    print('joint unresolved',len(both),sorted(both))
    assert [len(r) for r in retained]==[17,12] and len(both)==12
    return both


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    report(evaluate)
