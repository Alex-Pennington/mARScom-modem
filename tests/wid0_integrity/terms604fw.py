# SPDX-License-Identifier: GPL-3.0-or-later
"""Gain-score decomposition for a fixed proposal union. No changes to delivery."""
import union604fv as u
from union604fv import f,h,np


def terms(word,corr,used):
    z=corr[np.arange(40),:,h.labels(word)]
    g=h.weights()@z
    fit=2*(z*g.conj()).real
    penalty=abs(g)**2
    return np.stack((fit*used,penalty*used))


def components(records,full):
    target,options,shared,corr,used=records
    split={}
    for word,total in full.items():
        pieces=terms(word,corr,used)
        values=pieces[0]-pieces[1]
        folds=values.reshape(10,4,15).sum(axis=0)
        assert abs(folds.sum()-total)<1e-8
        split[word]=folds
    return split


def evaluate(seed,records):
    target,options,shared,corr,used=records
    pools,full,_=u.data(seed,records)
    c=pools['union']
    split=components(records,full)
    assert target in split and np.all(used[:,7]==1)
    base=u.compare(target,c,full)[0]
    if seed==4808152:
        win=max(full,key=full.get)
        assert c[win]==35 and f.fr.t.distance(win,target)==17
        delta=terms(target,corr,used)-terms(win,corr,used)
        fit,pen=delta.sum(axis=1)
        per=delta[0]-delta[1]
        assert abs(per.sum()+59.516935755375016)<1e-8
        for j in np.flatnonzero(used.sum(axis=0)):
            print('finger',j-7,'uses',int(used[:,j].sum()),
                  'fit/penalty/total',fit[j],pen[j],fit[j]-pen[j],
                  'folds',per[:,j].reshape(10,4).sum(axis=0).tolist())
        print('total diff',per.sum(),'folds',per.reshape(10,4,15).sum(axis=(0,2)).tolist())
    # Excluding a fold removes its contribution to the final score only.
    for name in ['center',0,1,2,3]:
        values={x:float(z[:,7].sum() if name=='center' else z.sum()-z[name].sum())
                for x,z in split.items()}
        front,ranks,dom=u.compare(target,c,values)
        print(seed,name,'set',len(front),'ranks',ranks,'dom',dom,
              f.outcome(target,c,front),'new',len(front-base),'lost',len(base-front),
              'margin',round(values[target]-max((v for x,v in values.items() if x!=target),
                                              default=-np.inf),4),flush=True)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    f.report(evaluate)
