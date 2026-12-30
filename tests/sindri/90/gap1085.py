# SPDX-License-Identifier: GPL-3.0-or-later
"""Compare constrained costs at the first divergent bit and later prefixes."""
from release1084 import Path,sys,np,pinned,scale,omit,winners
from commit1075 import forced,observe


def check(row,i=632):
    v = np.clip(row.sum(1),-127,127).tolist()
    h = winners(v)
    rolling,terminal,_ = observe(v,1920)
    bit = terminal[i]
    assert bit==(h[-1]>>i)&1 and rolling[i]==(h[i+34]>>i)&1
    gaps = []
    for j,costs in enumerate(forced(v,i),i):
        assert costs[(h[j]>>i)&1]==min(costs)
        gaps.append(costs[1-bit]-costs[bit])
    last = max((j for j in range(i+34,len(h)) if (h[j]>>i)&1!=bit),default=None)
    ties = [j for j,v in enumerate(gaps,i) if j>=i+34 and not v]
    return gaps[34:46],last,ties,gaps[-1]


def report(folder):
    data = pinned(folder,'10500102-0')
    for n in (1,2,8):
        row = scale(data,n)[1]
        for label,x in [('full',row),('omit1',omit(row,1))]:
            print(n,label,check(x),flush=True)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    report(Path(sys.argv[1]))
