# SPDX-License-Identifier: GPL-3.0-or-later
"""Can occurrence in the shifted control screen out shared wrong words?"""
from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory
import agreement604gq as aq
from agreement604gq import np,h,gp,closed,build,variants,shared,report


def subtract(counts,negative):
    return Counter({w:n for w,n in counts.items() if w not in negative})


def intersection(counts,frames,mask):
    from front604fu import frontier
    fronts=[frontier(counts,{w:float(h.score(w,z,mask).sum()) for w in counts})
            for z in frames]
    return set.intersection(*fronts)


def sample(record,exe):
    target,options,_,corr,used,raw=record
    panel=options[::384]
    assert len(panel)==4
    masks=variants(used)
    views=[]
    for k,z in enumerate([corr,raw]):
        scores=np.stack([gp.metrics(z,h.labels(row[0]),masks) for row in panel])
        words=closed(exe,scores)
        np.testing.assert_array_equal(words[:,0],[row[k+1] for row in panel])
        views.append(words)
    return np.stack(views)


def analysis(seed,record,words):
    target,_,_,corr,used,raw=record
    masks=variants(used)
    n=1536 if seed==4801966 else 4
    assert words.shape==(2,n,19)
    data=Counter()
    for i,triple in enumerate(gp.TRIPLES,1):
        before=shared(words[:,:,i])
        control=shared(words[:,:,i+9])
        after=subtract(before,control)
        assert set(after).isdisjoint(control) and set(after)==set(before)-set(control)
        data['matches']+=sum(before.values())
        data['exact']+=before[target]
        data['lost']+=before[target]-after[target]
        data['wrong left']+=sum(after.values())-after[target]
        data['correct masks removed']+=int(target in before and target not in after)
        for name,c in [('before',before),('after',after)]:
            pool=intersection(c,[corr,raw],masks[i])
            label=('empty' if not pool else 'multiple' if len(pool)>1
                   else 'exact' if pool=={target} else 'wrong')
            data[name+' '+label]+=1
            data[name+' truth kept']+=int(target in pool)
            if seed==4801966:
                print(triple,name,'unique',len(c),'shared',sum(c.values()),
                      'intersection',len(pool),'truth',target in pool)
    print(seed,dict(data))
    return data


def evaluate(seed,record,exe):
    words=aq.replay(record,exe) if seed==4801966 else sample(record,exe)
    return analysis(seed,record,words)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    with TemporaryDirectory() as work:
        exe=Path(work)/'closed'
        build(exe)
        totals=Counter()
        def run(seed,record):
            result=evaluate(seed,record,exe)
            if seed!=4801966:
                totals.update(result)
        report(run)
        print('nine controls',dict(totals))
