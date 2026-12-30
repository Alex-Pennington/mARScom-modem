# SPDX-License-Identifier: GPL-3.0-or-later
"""Challenge aggregate ordering after deleting one repeat before clipping."""
from compare1081 import Path,sys,pinned,Random,scale,rivals,pair,cost,errors,np


def omit(row,j):
    reduced = row.copy()
    reduced[:,j] = 0
    assert np.array_equal(reduced.sum(axis=1),np.delete(row,j,axis=1).sum(axis=1))
    return reduced


def report(folder):
    data = pinned(folder,'10500102-0')
    truth = Random(10500102).randbytes(240)
    words = (truth,*rivals(data,truth))
    for n in (1,2,8):
        for name,row in zip(('half','quarter'),scale(data,n)[1:],strict=True):
            full = pair(row)
            for j in range(4):
                reduced = omit(row,j)
                costs = [0]+[cost(reduced,truth,w)[1] for w in words[1:]]
                minimum = [i for i,x in enumerate(costs) if x==min(costs)]
                actual = pair(reduced)
                choices = [words.index(x) if x in words else -1 for x in actual]
                lost = [int(a==truth and b!=truth) for a,b in zip(full,actual,strict=True)]
                print(n,name,j,costs,minimum,choices,[errors(truth,w) for w in actual],lost)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    report(Path(sys.argv[1]))
