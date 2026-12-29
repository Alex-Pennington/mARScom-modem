"""Exact native branch costs over the eight encoder steps affected by two bits."""
from collections import Counter
from pathlib import Path
import sys

from count941 import metric
from parity984 import encode, options, rows
from fixed983 import SIDES


def local(word, j, v):
    costs = []
    full = []
    for candidate in options(word, j):
        code = list(encode(candidate))
        costs.append(sum(2*code[k]*v[k] for k in range(2*j,2*j+16)))
        full.append(metric(candidate,v[:3840]))
    assert len({a-b for a,b in zip(full,costs)}) == 1
    return [x-min(costs) for x in costs]


def label(costs, value):
    return 'miss' if costs[value] else 'hit' if costs.count(0)==1 else 'tie'


def run(log, dirs):
    hist = {s: Counter() for s in SIDES}
    for key,j,a,b,ref,scores,_,word,v in rows(log, dirs):
        costs = local(word,j,v)
        winner = costs.index(0) if costs.count(0)==1 else 0
        h = hist[a,b]
        h['pcm_'+label(costs,scores.index(0))] += 1
        h['truth_'+label(costs,ref)] += 1
        h['fixed'] += (winner & ref).bit_count()
        h['damaged'] += (winner & ~ref).bit_count()
        print(key,j,a,b,ref,scores.index(0),costs,winner)
    for side, counts in hist.items():
        print(side,dict(counts))


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    run(Path(sys.argv[1]), list(map(Path,sys.argv[2:])))
