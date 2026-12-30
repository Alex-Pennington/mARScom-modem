# SPDX-License-Identifier: GPL-3.0-or-later
"""Projection intersection without stock paths on disjoint saved traces."""
from itertools import combinations
from repeat1059 import bound,unpacked
from random import Random
from project1062 import Path,sys,project,metrics,packed,rolling


def survivors(stock,half):
    donors = {}
    for n in (2,3):
        donors.update(zip(combinations(range(4),n),
                          map(packed,project(stock,half,n)),strict=True))
    return donors,[{w for c,w in donors.items() if j not in c} for j in range(4)]


def check(src,folder,key,suffix):
    stock,half = metrics(src,folder,key,suffix,True)
    donors,groups = survivors(stock,half)
    choices = set.intersection(*groups)
    truth = (src/(key+suffix)).read_bytes()[:240]
    assert truth==Random(int(key.split('-')[0])).randbytes(240)
    def errors(w):
        return sum((x^y).bit_count() for x,y in zip(w,truth,strict=True))
    print(key,'stock',errors(packed(rolling(stock))),'half',errors(packed(rolling(half))),
          'survivor errors',sorted(map(errors,choices)))
    if not choices:
        print('donor errors',[(c,errors(w)) for c,w in donors.items()])
        for j,g in enumerate(groups):
            if truth not in g:
                print('excluded',j,'legal bound',bound(unpacked(truth),[unpacked(w) for w in g]))
    return choices=={truth}


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    other,src,folder = map(Path,sys.argv[1:])
    ok = [check(other,other,f'{seed}-0','.cache') for seed in (9680101,9680102)]
    if all(ok):
        for seed in (10030101,10030102):
            check(src,folder,f'{seed}-intact','')
