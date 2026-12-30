# SPDX-License-Identifier: GPL-3.0-or-later
"""Keep original agreements and union by word and training identity."""
from disjoint604gt import aq,gp,h,np,PANEL,Path,TemporaryDirectory,report,Counter
import disjoint604gt as gt


def counts(views):
    # Each index refers to the same first-pass proposal in every arm.
    result=Counter()
    for row in zip(*(view.T for view in views),strict=True):
        result.update({x for x,y in row if x==y})
    return result


def analysis(seed,r,a):
    target,options,_,corr,used,raw=r
    assert a.shape==(2,len(options),3)
    base,chosen,shift=a.transpose(2,0,1)
    before=counts([base])
    assert before==aq.shared(base)
    lost=np.flatnonzero((base==target).all(axis=0)&(chosen[0]==chosen[1])&(chosen[0]!=target))
    wrongs=chosen[0,lost]
    print(seed,'direct losses',lost.tolist(),'already in base',[int(before[w]) for w in wrongs])
    previous=[]
    for name,views in [('original',[base]),('selected',[base,chosen]),('shifted',[base,shift])]:
        c=counts(views)
        assert all(c[w]>=n for w,n in before.items())
        print(name,'distinct',len(c),'truth',c[target],'largest',max(c.values()),
              'wrong support',[c[w] for w in wrongs])
        for k,z in enumerate([corr,raw]):
            scores={w:float(h.score(w,z,used).sum()) for w in c}
            front,ranks,dom=aq.compare(target,c,scores)
            if name=='original':
                previous.append(front)
            new=front-previous[k]-{target}
            if len(wrongs):
                direct=[float(scores[target]-scores[w]) for w in wrongs]
                print('truth score minus direct rivals',np.round(direct,4).tolist())
            if target not in front:
                rivals=[w for w in c if w!=target and scores[w]>scores[target] and c[w]>=c[target]]
                print('strict score dominators and support',
                      sorted((c[w],round(scores[w]-scores[target],4)) for w in rivals))
            print(gp.gn.FRAMES[k],'size',len(front),'truth',target in front,'ranks',ranks,
                  'dominators',dom,'new wrongs',len(new),'direct',[w in front for w in wrongs])


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    with TemporaryDirectory() as d:
        exe=Path(d)/'closed'
        aq.build(exe)
        report(lambda s,r:analysis(s,r,gt.evaluate(s,r,exe)))
