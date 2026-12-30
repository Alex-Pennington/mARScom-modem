# SPDX-License-Identifier: GPL-3.0-or-later
"""Contrast previously unlisted output words with both fixed rivals."""
from delete1082 import Path,sys,pinned,Random,scale,rivals,pair,cost,errors,omit


def report(folder):
    data = pinned(folder,'10500102-0')
    truth = Random(10500102).randbytes(240)
    fixed = (truth,*rivals(data,truth))
    rows = {(n,j):omit(scale(data,n)[1],j) for n,j in [(1,0),(1,1),(2,1),(8,1)]}
    outputs = {k:pair(row) for k,row in rows.items()}
    extra = tuple(dict.fromkeys(w for p in outputs.values() for w in p if w not in fixed))
    assert extra and all(errors(truth,w)==8 for w in extra)
    words = (*fixed,*extra)
    for k,row in rows.items():
        costs = [0]+[cost(row,truth,w)[1] for w in words[1:]]
        minimum = [i for i,x in enumerate(costs) if x==min(costs)]
        chosen = [words.index(w) for w in outputs[k]]
        print(k,costs,minimum,chosen,[costs[c]-min(costs) for c in chosen])


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    report(Path(sys.argv[1]))
