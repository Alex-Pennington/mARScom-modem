"""Compare two retained paths before using the reference payload for scoring."""
from pathlib import Path
import sys

from agree922 import load
from metric916 import encode
from prefix918 import EDGES,trace


def observe(v, length):
    inf = 10**9
    costs, words = [0]+[inf]*63, [0]*64
    emitted = []
    for j in range(len(v)//2):
        u,w = v[2*j:2*j+2]
        nxt, paths = [inf]*64,[0]*64
        for s,b,t,x,y in EDGES:
            if costs[s] == inf:
                continue
            d = costs[s]+2*(x*u+y*w)
            if d < nxt[t]:
                nxt[t] = d
                paths[t] = words[s] | (b<<j)
        costs,words = nxt,paths
        winner = words[costs.index(min(costs))]
        if j == length-1:
            prefix = [(winner>>i)&1 for i in range(length)]
        if 34 <= j < length+34:
            emitted.append((winner>>(j-34))&1)
    terminal = [(winner>>i)&1 for i in range(length)]
    assert len(emitted)==length and prefix==terminal
    mask = [i for i,(a,b) in enumerate(zip(encode(emitted),encode(terminal),strict=True))
            if a!=b]
    return emitted,terminal,mask


def run(fresh,long,short):
    for folder,stem in [(fresh,'9240101-'),(fresh,'9240102-'),(long,''),(short,'')]:
        for kind in ('noise','intact'):
            truth,v = load(folder/(stem+kind))
            emitted,terminal,mask = observe(v,1920)
            # Only score the observations after the set is fixed.
            bad,history = trace(truth,v,targets=(653,656))
            wrong = [i for i,b in enumerate(emitted) if b!=truth[i]]
            full = [i for i,b in enumerate(terminal) if b!=truth[i]]
            assert sorted(i^7 for i in wrong)==bad and tuple(full)==history[1919][-1]
            assert all(1260<=j<1440 for j in mask)
            local = [j-1260 for j in mask]
            print(stem or ('long' if folder==long else 'short'),kind,wrong,full,local)
            if stem=='9240101-' and kind=='noise':
                print('coverage', sorted(set(local)&{33,55,57}))


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    run(*map(Path,sys.argv[1:]))
