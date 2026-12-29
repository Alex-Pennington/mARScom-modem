# SPDX-License-Identifier: GPL-3.0-or-later
"""Measure whole-word coverage, without returning any decision to the receiver."""
from pathlib import Path
import json
import sys

from disjoint604e import MARK, MANIFEST, ROSTER, bits, capture, cases, image, reduced


def coverage(words,truth,output):
    a,b = [''.join(w[j] for w in words) for j in (0,1)]
    n = len(truth)
    assert n==b.find(MARK) and output==b[:n]
    stats = []
    best = list(b)
    for i,(_,_,_,q,alt) in enumerate(words):
        start = i*40
        end = min(start+40,n)
        if start>=n:
            break
        ix = range(start,end)
        first = {j for j in ix if a[j]!=truth[j]}
        second = {j for j in ix if b[j]!=truth[j]}
        if not (first or second):
            continue
        eligible = end-start==40 and q>=.25
        if eligible and len(first)<len(second):
            best[start:end] = a[start:end]
        stats.append((i,len(first),len(second),len(first & second),int(eligible)))
    assert ''.join(best).find(MARK)==n
    return stats,sum(x!=y for x,y in zip(truth,best[:n],strict=True))


def run(root,dest,cache=False):
    files = image(root,MANIFEST)
    assert [r[0][0] for _,r in cases(files)]==ROSTER
    roster = list(cases(files,3,1,3))
    ids = [r[0][0] for _,r in roster]
    assert len(set(ids))==8 and not set(ids).intersection(ROSTER)
    if not cache:
        dest.mkdir(mode=0o700)
    for order,row in roster:
        t,truth,(base,_) = reduced(row)
        path = dest/str(t[0])
        if not cache:
            words = capture(order,row)
            with path.open('x') as f:
                json.dump(words,f)
        stats,bound = coverage(json.loads(path.read_text()),bits(truth),bits(base[-1]))
        print(t[0],base[3],stats,'minimum errors',bound,flush=True)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    run(Path(sys.argv[1]),Path(sys.argv[2]),sys.argv[3:]==['cached'])
