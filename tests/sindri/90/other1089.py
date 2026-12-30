# SPDX-License-Identifier: GPL-3.0-or-later
"""Check the remaining single deletions without rerunning intact or omit-1."""
from transfer1088 import Path,sys,np,pinned,omit,winners,observe,Random,switches


def check(folder,key):
    truth = int.from_bytes(Random(int(key.split('-')[0])).randbytes(240),'little')
    full = pinned(folder,key)[1]
    for j in (0,2,3):
        v = np.clip(omit(full,j).sum(1),-127,127).tolist()
        h = winners(v)
        a,b,_ = observe(v,1920)
        assert len(a)==len(b)==1920
        assert all(x==(h[i+34]>>i)&1 for i,x in enumerate(a))
        assert all(x==(h[-1]>>i)&1 for i,x in enumerate(b))
        emitted = sum(int(x)<<i for i,x in enumerate(a))
        terminal = sum(int(x)<<i for i,x in enumerate(b))
        rolling,late = emitted^truth,terminal^truth
        print(key,j,'rolling only, both, terminal only',
              (rolling&~late).bit_count(),(rolling&late).bit_count(),
              (late&~rolling).bit_count(),list(switches(h,emitted,truth,1920)),flush=True)


def report(folder,fresh):
    check(folder,'10500101-0')
    for seed in (10690101,10690102):
        for label in ('noise','intact'):
            check(fresh,f'{seed}-{label}')


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    report(*map(Path,sys.argv[1:]))
