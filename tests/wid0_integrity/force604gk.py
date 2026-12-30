# SPDX-License-Identifier: GPL-3.0-or-later
"""Can a correction confined to chosen label positions ever recover the word?"""
from symbols604ge import matched,soft_bits,closed,compare,decode,np,h,f,report


def signs(labels):
    return np.array([[1,1],[1,-1],[-1,1],[-1,-1]])[labels]


def solve(soft,labels,positions,forced=None):
    # Every path disagreeing at one or more forced bits loses at least
    # 2M there. Its possible advantage elsewhere cannot exceed 2*sum(abs).
    fixed=np.zeros(40,dtype=bool)
    fixed[list(positions)]=True
    if soft.shape!=(40,2) or not np.isfinite(soft).all():
        raise ValueError('expected 40 finite pairs')
    pins=labels if forced is None else forced
    M=2*float(abs(soft[~fixed]).sum())+1
    modified=soft.copy().astype(float)
    modified[fixed]=M*signs(pins[fixed])
    word=np.packbits(closed(modified.ravel())).tobytes().hex()
    rival=h.labels(word)
    np.testing.assert_array_equal(rival[fixed],pins[fixed])
    gap=((signs(labels)-signs(rival))*soft).sum()
    if forced is None:
        assert gap<=1e-8
    return word,float(gap)


def bonus(soft,labels,positions):
    """Infimum additive weight per bit toward truth, for short position lists."""
    from itertools import product
    if not 1<=len(positions)<=2 or len(set(positions))!=len(positions):
        raise ValueError('require one or two distinct positions')
    # Within the truth-matching class no selected-bit bonus can break a tie.
    # A strict adverse perturbation exposes any tied nonidentical codeword.
    w,_=solve(soft-1e-5*signs(labels),labels,positions)
    if not np.array_equal(h.labels(w),labels):
        raise ValueError('no certified strict victory within the matching class')
    limit=0.
    for alternative in product(range(4),repeat=len(positions)):
        forced=labels.copy()
        forced[list(positions)]=alternative
        changes=np.count_nonzero(signs(forced)!=signs(labels))
        if not changes:
            continue
        word,_=solve(soft,labels,positions,forced)
        excess=((signs(h.labels(word))-signs(labels))*soft).sum()
        limit=max(limit,float(excess)/(2*changes))
    return limit


def evaluate(seed,record):
    target,_,_,corr,used,raw=record
    labels=h.labels(target)
    for frame,z in [('native',corr),('flat',raw)]:
        metric=matched(z,used,labels)
        soft=soft_bits(metric)
        baseline=decode(target,z,used)
        outputs=[]
        for pos in [(),(17,),(33,),(17,33)]:
            word,gap=solve(soft,labels,pos)
            if not pos:
                assert word==baseline
            other=h.labels(word)
            symbol,bit=compare(metric,soft,labels,other)
            assert abs(bit.sum()-gap)<1e-8
            assert np.all(bit[list(pos)]==0) and np.all(symbol[list(pos)]==0)
            if baseline==target:
                assert word==target
            outputs.append((word,gap))
            print(seed,frame,len(pos),pos,f.fr.t.distance(target,word),
                  f.fr.t.distance(baseline,word),round(gap,6),round(float(symbol.sum()),6))
        if seed==4801966:
            assert f.fr.t.distance(target,outputs[-1][0])==27 and outputs[-1][1]<-330
            assert f.fr.t.distance(baseline,outputs[-1][0])==2
        if seed==4808102:
            for pos,entry in [((17,),1),((17,33),3)]:
                assert outputs[entry][0]==target
                limit=bonus(soft,labels,pos)
                for delta in [-1e-5,1e-5]:
                    updated=soft.copy()
                    updated[list(pos)]+=(limit+delta)*signs(labels[list(pos)])
                    assert (solve(updated,labels,())[0]==target)==(delta>0)
                print(seed,frame,'bonus',pos,limit)
        a,b,c,d=(r[1] for r in outputs)
        assert a<=min(b,c)+1e-8 and max(b,c)<=d+1e-8


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    report(evaluate)
