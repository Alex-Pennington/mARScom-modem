# SPDX-License-Identifier: GPL-3.0-or-later
"""Compare native, flat, union and agreement sets on identical stored observations."""
import front604fu as f
from front604fu import Counter, h, np

# Total agreements, distinct words, truth votes, surviving words.
BASE={4800329:(1051,85,535,4),4909562:(1196,91,216,3),4808152:(861,88,0,5),
      4802150:(1536,1,1536,1),4902794:(1006,46,560,1),4905700:(1536,1,1536,1)}


def pools(options):
    native=Counter(x for _,x,y in options)
    flat=Counter(y for _,x,y in options)
    shared=Counter(x for _,x,y in options if x==y)
    return dict(shared=shared,native=native,flat=flat,union=native+flat)


def compare(target,counts,scores):
    subset={x:scores[x] for x in counts}
    front=f.frontier(counts,subset)
    rivals={x for x in counts if target in counts and x!=target
            and counts[x]>=counts[target] and scores[x]>=scores[target]
            and (counts[x],scores[x])!=(counts[target],scores[target])}
    assert (target in front)==(target in counts and not rivals)
    ranks=None if target not in counts else (
        1+sum(n>counts[target] for n in counts.values()),
        1+sum(s>scores[target] for s in subset.values()))
    return front,ranks,len(rivals)


def data(seed,record):
    target,options,counts,corr,used=record
    f.fr.summarize(target,options)
    sets=pools(options)
    assert sets['shared']==counts and sum(sets['union'].values())==3072
    scores={x:float(h.score(x,corr,used).sum()) for x in sets['union']}
    front=f.frontier(counts,{x:scores[x] for x in counts})
    assert (sum(counts.values()),len(counts),counts[target],len(front))==BASE[seed]
    return sets,scores,front


def evaluate(seed,record):
    target=record[0]
    sets,scores,old=data(seed,record)
    for name,c in sets.items():
        front,ranks,dom=compare(target,c,scores)
        if seed==4808152 and name=='union':
            rival=max(scores,key=scores.get)
            assert ranks==(88,2) and dom==1 and f.fr.t.distance(target,rival)==17
            assert [pool[rival] for pool in sets.values()]==[13,18,17,35]
            assert [pool[target] for pool in sets.values()]==[0,2,0,2]
            assert abs(scores[rival]-scores[target]-59.516935755375)<1e-8
            assert sum(rival in (x,y) for _,x,y in record[1])==22
        print(seed,name,len(c),c[target],ranks,dom,len(front),
              'added',len(front-old),'removed',len(old-front),
              f.outcome(target,c,front),flush=True)
        if name=='union' and target in c:
            for x in sorted(front,key=scores.get):
                if scores[x]>scores[target] and c[x]>=c[target]:
                    print('dominant rival',f.fr.t.distance(target,x),
                          [pool[x] for pool in sets.values()],scores[x]-scores[target])


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    f.report(evaluate)
