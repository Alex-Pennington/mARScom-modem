# SPDX-License-Identifier: GPL-3.0-or-later
"""Check adjacent winner switches against already committed wrong bits."""
from switch1087 import Path,sys,np,pinned,omit,winners,observe,Random


def switches(hist,emitted,truth,n,lag=34):
    for j in range(lag+1,len(hist)):
        # At j-1 the bit j-1-lag has already been released.
        mask = (1<<min(j-lag,n))-1
        before,after = hist[j-1]^truth,hist[j]^truth
        fixed = mask & before & ~after & (emitted^truth)
        broken = mask & ~before & after & ~(emitted^truth)
        if fixed.bit_count()>=2:
            yield j,fixed.bit_count(),broken.bit_count(),(after & ~before & ((1<<min(j,n))-1)).bit_count()


def check(folder,key):
    truth = int.from_bytes(Random(int(key.split('-')[0])).randbytes(240),'little')
    full = pinned(folder,key)[1]
    for name,row in [('full',full),('omit1',omit(full,1))]:
        v = np.clip(row.sum(1),-127,127).tolist()
        h = winners(v)
        a,b,_ = observe(v,1920)
        assert len(a)==len(b)==1920
        assert all(x==(h[i+34]>>i)&1 for i,x in enumerate(a))
        assert all(x==(h[-1]>>i)&1 for i,x in enumerate(b))
        emitted = sum(int(x)<<i for i,x in enumerate(a))
        terminal = sum(int(x)<<i for i,x in enumerate(b))
        print(key,name,(emitted^truth).bit_count(),(terminal^truth).bit_count(),
              list(switches(h,emitted,truth,1920)),flush=True)


def report(folder,fresh):
    check(folder,'10500101-0')
    for seed in (10690101,10690102):
        for label in ('noise','intact'):
            check(fresh,f'{seed}-{label}')


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    report(*map(Path,sys.argv[1:]))
