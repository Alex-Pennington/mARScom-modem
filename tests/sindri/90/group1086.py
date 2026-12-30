# SPDX-License-Identifier: GPL-3.0-or-later
"""Check release margins for each remaining error independently."""
from gap1085 import Path,sys,np,pinned,omit,winners,forced,observe
from release1084 import Random,unpacked


def report(folder):
    row = pinned(folder,'10500102-0')[1]
    truth = unpacked(Random(10500102).randbytes(240))
    for name,x in [('omit1',omit(row,1)),('full',row)]:
        v = np.clip(x.sum(1),-127,127).tolist()
        h = winners(v)
        rolling,end,_ = observe(v,1920)
        assert list(end)==truth
        assert [j for j,b in enumerate(rolling) if b!=truth[j]]==(
            [632,633,636,637,638,639,641,642] if name=='omit1' else [])
        for i in (633,636,637,638,639,641,642):
            bit = truth[i]
            gaps = {}
            last = None
            for j,c in enumerate(forced(v,i),i):
                choice = (h[j]>>i)&1
                assert c[choice]==min(c)
                if j>=i+34:
                    gaps[j] = c[1-bit]-c[bit]
                    if choice!=bit:
                        last = j
            assert rolling[i]==(h[i+34]>>i)&1
            print(name,i,i+34,gaps[i+34],last,gaps[677],
                  [j for j,g in gaps.items() if not g],gaps[len(h)-1],flush=True)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    report(Path(sys.argv[1]))
