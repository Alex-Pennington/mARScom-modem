"""Exact two-excursion obstruction on 8260102 for monotone trailing weights."""
import sys

from check824 import read, require, encode, changes
from check826 import CASES, validate, scores
from check685 import witness

EVENTS = ({655,656},{693,695,696})


def masks(d):
    truth = d['truth']
    ref = encode(truth)
    edits = set.union(*EVENTS)
    require(changes(d['full'],truth)==edits==changes(d['emitted'],truth[:776]),'errors')
    sets = []
    for event in EVENTS:
        edited = [x^int(i in event) for i,x in enumerate(truth)]
        sets.append({j-1260 for j in changes(encode(edited),ref)})
    a,b = sets
    require(len(a)==len(b)==10 and 0<=min(a)<max(a)<min(b)<max(b)<180,'support')
    require({i-1260 for i in changes(encode(d['full']),ref)}==a|b,'closure')
    return sets


def cost(x,sets):
    return tuple(sum(x[i] for i in group) for group in sets)


def prefixes(values):
    # Sorted by observed error, tied frames enter together.
    v = [0]*180
    for level in sorted({z for _,_,z in values}):
        for i,x,z in values:
            if level==z:
                v[i] += x
        yield v.copy()


def run(path):
    data = read(path)
    target, = [r for r in data if r['seed']==8260102 and r['task'].endswith('813-noise')]
    b = target['blocks'][7]
    require(b['before_finish'] and b['passed'] and set(b['bits'])==set.union(*EVENTS),'release')
    sets = masks(b['snapshot'])
    for r,key in zip(data,CASES,strict=True):
        rows,q = validate(r,key)
        curves = list(prefixes(scores(rows,q)['trailing']))
        raw = curves[-1]
        native = [max(-127,min(127,x)) for x in raw]
        low = tuple(witness(x)[0] for x in (native,raw))
        print(key,low,cost(native,sets),cost(raw,sets))
        if r is not target:
            require(min(low)>0,'control rival')
            continue
        v = [cost(x,sets) for x in curves]
        sums = [a+12*b for a,b in v]
        terms = [x[i] for x in curves for i in set.union(*sets)]
        require(len(v)==34 and max(sums)<0 and min(terms)>=-127,'certificate')
        print('prefix pairs',v,'maximum',max(sums),'range',min(terms),max(terms))
        print('clipping',[(i,x,y) for i,(x,y) in enumerate(zip(raw,native))
                          if i in set.union(*sets) and x!=y])


if __name__=='__main__':
    run(*sys.argv[1:])
