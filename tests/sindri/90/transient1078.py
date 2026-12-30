# SPDX-License-Identifier: GPL-3.0-or-later
"""Probe transient changes at adjacent release times on held traces."""
from lag1076 import np,Path,sys,pinned,donors,winners,Random
from support929 import observe


def excursions(history,n,lag=34):
    assert lag>=1 and len(history)>=n+lag+1
    for i in range(n-1):
        a,b,c = [(history[i+lag+k]>>i)&3 for k in (0,1,2)]
        if a==c and a^b==3:
            yield i,a,b


def check(folder,key):
    truth = int.from_bytes(Random(int(key.split('-')[0])).randbytes(240),'little')
    traces = pinned(folder,key)
    events = []
    for name,_,rows in donors(traces):
        v = np.clip(rows.sum(1),-127,127).tolist()
        hist = winners(v)
        emitted,terminal,_ = observe(v,1920)
        assert all(emitted[i]==(hist[i+34]>>i)&1 and terminal[i]==(hist[-1]>>i)&1
                   for i in range(1920))
        for i,a,b in excursions(hist,1920):
            rolling = emitted[i]+2*emitted[i+1]
            final = terminal[i]+2*terminal[i+1]
            assert rolling==(a&1)+(b&2) and rolling not in (a,b)
            events.append((name,i,a,b,rolling,final,(truth>>i)&3))
    print(key,len(events),events,flush=True)


def report(folder,fresh):
    data = pinned(folder,"10500102-0")
    name,_,rows = next(donors(data))
    hist = winners(np.clip(rows.sum(1),-127,127).tolist())
    assert name=="01" and list(excursions(hist,1920))==[(636,0,3)]
    check(folder,'10500101-0')
    for seed in (10690101,10690102):
        for label in ('noise','intact'):
            check(fresh,f'{seed}-{label}')


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    report(*map(Path,sys.argv[1:]))
