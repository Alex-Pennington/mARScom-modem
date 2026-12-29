"""Can combinations of the existing rival changes repair a rolling payload?"""
from pathlib import Path
import sys

from context1006 import masks, observe, records


def mask(bits):
    return sum(1 << b for b in bits)


def positions(word):
    return [j for j in range(word.bit_length()) if (word >> j)&1]


def basis(words):
    pivots = {}
    for i,w in enumerate(words):
        path = 1 << i
        while w:
            k = w.bit_length()-1
            if k not in pivots:
                pivots[k] = (w,path)
                break
            v,choices = pivots[k]
            w ^= v
            path ^= choices
    return list(pivots.values())


def minimum(errors, words):
    rows = basis(words)
    assert len(rows) <= 20
    current, choices = errors, 0
    best, reported, ties = current.bit_count(), (current,0), 1
    # Gray order visits every distinct output exactly once.
    for j in range(1,1 << len(rows)):
        w,p = rows[(j & -j).bit_length()-1]
        current ^= w
        choices ^= p
        score = current.bit_count()
        if score < best:
            best, reported, ties = score, (current,choices), 1
        elif score == best:
            ties += 1
    residual, witness = reported
    check = set(positions(errors))
    for i in positions(witness):
        check.symmetric_difference_update(positions(words[i]))
    assert mask(check) == residual and len(check) == best
    return len(rows), best, ties, positions(witness), sorted(check)


def run(fresh,log):
    pool = masks(log)
    for key,truth,v,_ in records(fresh):
        words = [mask(bits) for bits in sorted(pool[key.split('-')[0]])]
        early,full,_ = observe(v.tolist(),1920)
        for label,bits in [('rolling',early),('terminal',full)]:
            errors = mask(j for j,(x,y) in enumerate(zip(bits,truth,strict=True)) if x != y)
            rank,best,ties,choice,residual = minimum(errors,words)
            if key.endswith('intact'):
                assert not errors and not best and ties == 1
            print(key,label,errors.bit_count(),len(words),rank,best,ties,choice,residual)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    run(*map(Path,sys.argv[1:]))
