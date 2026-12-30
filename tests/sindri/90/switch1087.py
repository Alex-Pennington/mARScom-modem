# SPDX-License-Identifier: GPL-3.0-or-later
"""Compare adjacent complete survivor prefixes without stitching decisions."""
from group1086 import Path,sys,np,pinned,omit,winners,observe,Random


def differences(a,b,n):
    return [j for j in range(n) if ((a^b)>>j)&1]


def report(folder):
    full = pinned(folder,'10500102-0')[1]
    truth = int.from_bytes(Random(10500102).randbytes(240),'little')
    for name,row in [('omit1',omit(full,1)),('full',full)]:
        v = np.clip(row.sum(1),-127,127).tolist()
        h = winners(v)
        a,b,_ = observe(v,1920)
        assert all(x==(h[i+34]>>i)&1 for i,x in enumerate(a))
        assert all(x==(h[-1]>>i)&1 for i,x in enumerate(b))
        assert not differences(truth,h[-1],1920)
        emitted = sum(int(x)<<i for i,x in enumerate(a))
        print(name,'rolling errors',differences(emitted,truth,1920))
        for j in (676,677):
            print(j,'wrong prefix',differences(h[j],truth,j+1),
                  'diff from released',differences(h[j],emitted,j-34+1))
        print('changed in shared prefix',differences(h[676],h[677],677))


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    report(Path(sys.argv[1]))
