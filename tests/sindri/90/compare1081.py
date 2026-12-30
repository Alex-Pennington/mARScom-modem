# SPDX-License-Identifier: GPL-3.0-or-later
"""Compare two frozen rivals to truth under the same weak interval."""
from repeat1080 import (Path,sys,Random,np,pinned,donors,pair,common,errors,
                        encode,unpacked,gaps,contributions)
from cross1073 import scale,symmetric


def rivals(data,truth):
    three, = symmetric(*scale(data,1))[1]
    seven, = common({name:(c,pair(rows)[1]) for name,c,rows in donors(data)})-{truth}
    assert [errors(truth,x) for x in (three,seven)]==[3,7]
    return three,seven


def cost(row,truth,w):
    a,b = [np.fromiter(encode(unpacked(x)),dtype=np.int64) for x in (truth,w)]
    parts,change,total = contributions(row,2*(b-a))
    assert sum(parts)+change==total==sum(gaps(truth,w,row))
    return parts[1],total


def report(folder):
    data = pinned(folder,'10500102-0')
    truth = Random(10500102).randbytes(240)
    words = (truth,*rivals(data,truth))
    for n in range(1,9):
        for name,row in zip(('half','quarter'),scale(data,n)[1:],strict=True):
            stats = [cost(row,truth,w) for w in words[1:]]
            values = [0]+[x[1] for x in stats]
            minimum = [i for i,x in enumerate(values) if x==min(values)]
            actual = pair(row)
            chosen = [words.index(w) if w in words else -1 for w in actual]
            print(n,name,stats,minimum,chosen,[errors(truth,w) for w in actual],flush=True)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    report(Path(sys.argv[1]))
