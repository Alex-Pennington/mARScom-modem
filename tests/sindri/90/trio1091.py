# SPDX-License-Identifier: GPL-3.0-or-later
"""Compare the final trio to every intermediate prefix on saved observations."""
from older1090 import Path,sys,metrics,np,winners,observe,differences


def events(hist,truth,emitted):
    for j in (691,703):
        mask = (1<<(j-34))-1
        before,after = hist[j-1]^truth,hist[j]^truth
        fixed = mask & before & ~after & (emitted^truth)
        broken = mask & ~before & after & ~(emitted^truth)
        restored = mask & before & ~after & ~(emitted^truth)
        relapse = mask & ~before & after & (emitted^truth)
        assert (mask & (before^after))==(fixed|broken|restored|relapse)
        print(j,'restored to correct release',differences(restored,0,j),
              'relapse to wrong release',differences(relapse,0,j))
        print(j,'fixed',differences(fixed,0,j),'broken',differences(broken,0,j),
              'prefix errors through prior release',differences(after,0,j-34))
    trio = [((x^truth)>>662)&7 for x in hist]
    starts = [j for j in range(664,len(hist)) if trio[j]==7 and (j==664 or trio[j-1]!=7)]
    print('trio starts',starts,'final',trio[-1])
    for i in range(662,665):
        changes = [j for j in range(i+1,len(hist)) if ((hist[j]^hist[j-1])>>i)&1]
        print(i,'release',i+34,'last flip',changes[-1] if changes else None,
              'flips after release',[j for j in changes if j>i+34])


def report(folder):
    for seed in (9680101,9680102):
        key = f'{seed}-0'
        truth = int.from_bytes((folder/(key+'.cache')).read_bytes()[:240],'little')
        _,half = metrics(folder,folder,key,'.cache',True)
        for j in (0,1):
            v = np.clip(np.delete(half,j,axis=1).sum(1),-127,127).tolist()
            h = winners(v)
            a,b,_ = observe(v,1920)
            assert len(a)==len(b)==1920
            assert all(x==(h[i+34]>>i)&1 for i,x in enumerate(a))
            assert all(x==(h[-1]>>i)&1 for i,x in enumerate(b))
            emitted,late = [sum(int(x)<<i for i,x in enumerate(seq)) for seq in (a,b)]
            assert (emitted^truth).bit_count()==(9 if seed==9680101 else 0)
            assert (late^truth)==(0 if seed==9680102 else (7<<662 if j else emitted^truth))
            print(seed,j)
            events(h,truth,emitted)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    report(Path(sys.argv[1]))
