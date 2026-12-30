# SPDX-License-Identifier: GPL-3.0-or-later
"""Locate the repeated eight-error rolling choice and account for its cost."""
from delete1082 import np,Path,sys,pinned,Random,scale,pair,cost,omit
from compare1081 import donors,encode,unpacked,gaps
from settle1039 import winners


def report(folder):
    data = pinned(folder,'10500102-0')
    truth = Random(10500102).randbytes(240)
    original, = [pair(x)[0] for label,_,x in donors(data) if label=='01']
    b = pair(omit(data[1],1))[0]
    diff = [i for i,(a,w) in enumerate(zip(unpacked(truth),unpacked(b),strict=True)) if a!=w]
    assert len(diff)==8
    x,y = [np.array(list(encode(unpacked(w))),dtype=np.int64) for w in (truth,b)]
    ix = np.flatnonzero(x!=y)
    print('same as 01',b==original,'bits',diff,'coded',ix.tolist())
    for n in (1,2,8):
        row = omit(scale(data,n)[1],1)
        assert pair(row)==(b,truth)
        v = np.clip(row.sum(1),-127,127)
        h = winners(v.tolist())
        assert all(bit==(h[i+34]>>i)&1 for i,bit in enumerate(unpacked(b)))
        assert all(bit==(h[-1]>>i)&1 for i,bit in enumerate(unpacked(truth)))
        parts = 2*(y[ix]-x[ix])*v[ix]
        assert sum(parts)==cost(row,truth,b)[1]==792
        j = diff[0]
        last = max(k for k,w in enumerate(h) if ((w>>j)&1)==((h[j+34]>>j)&1))
        print(n,'release',j+34,'last wrong',last,'inside/outside',gaps(truth,b,row),
              'parts',parts.tolist(),flush=True)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    report(Path(sys.argv[1]))
