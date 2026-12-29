"""Maximal union of weak-count flags with zero training false positives."""
from collections import Counter
import sys

from count819 import collect, require, FRESH, CASES, HELD, SHIFTED, CENTER


def envelope(rows):
    good = [g for _,bad,g in rows if not bad]
    require(good and all(len(g)==96 for g in good),'controls')
    return [min(v) for v in zip(*good,strict=True)]


def flags(g,limits):
    return [i+1 for i,(v,w) in enumerate(zip(g,limits,strict=True)) if v<w]


def run(*paths):
    seen = set()
    rows = [row for p,roster in zip(paths,(FRESH,CASES,HELD,SHIFTED,CENTER),strict=True)
            for row in collect(p,roster,seen)]
    require(len(rows)==44 and len(seen)==45 and sum(b for _,b,_ in rows)==9,'coverage')
    seed = lambda s: int(s.split('-')[0])
    seeds = {seed(s) for s,_,_ in rows}
    require(len(seeds)==17,'groups')
    full = envelope(rows)
    train,held = Counter(),Counter()
    for sd in sorted(seeds):
        other = [r for r in rows if seed(r[0])!=sd]
        limits = envelope(other)
        for name,bad,g in rows:
            if seed(name)!=sd:
                continue
            original = flags(g,full)
            test = flags(g,limits)
            require(set(original)<=set(test) and (bad or not original),'nesting')
            # Every simultaneous miss has an exact witness at each rank.
            if bad and not original:
                witnesses = Counter(min((v[i],s) for s,y,v in rows if not y)[1]
                                    for i in range(96))
                print('blocked',name,dict(witnesses))
            if bad or test:
                print(name,bad,len(original),len(test),test[:4])
            train[bad,bool(original)] += 1
            held[bad,bool(test)] += 1
    print('full',dict(train),'held',dict(held))


if __name__=='__main__':
    run(*sys.argv[1:])
