# SPDX-License-Identifier: GPL-3.0-or-later
"""Track fixed-rival costs and actual intersection choices across attenuation."""
from cost1072 import (sys,Path,np,Random,pinned,weak,symmetric,errors,donors,gaps)


def scale(data,n):
    assert 1<=n<=8
    out = [x.copy() for x in data]
    for src,a in zip(data,out,strict=True):
        a[1314:1328] = np.trunc(src[1314:1328]*n/8).astype(np.int64)
        assert np.array_equal(src[:1314],a[:1314]) and np.array_equal(src[1328:],a[1328:])
    return out


def report(folder):
    data = pinned(folder,'10500102-0')
    truth = Random(10500102).randbytes(240)
    low = weak(data,657,7)
    rival, = symmetric(*low)[1]
    assert errors(truth,rival)==3
    previous = {}
    for n in range(1,9):
        inputs = scale(data,n)
        if n in (1,8):
            for x,y in zip(inputs,low if n==1 else data,strict=True):
                np.testing.assert_array_equal(x,y)
        costs = {name:sum(gaps(truth,rival,rows)) for name,_,rows in donors(inputs)}
        assert len(costs)==14
        new = symmetric(*inputs)[1]
        print(n,'range',min(costs.values()),max(costs.values()),
              'tie',[k for k,v in costs.items() if not v],
              'favor truth',[k for k,v in costs.items() if v>0 and previous.get(k,0)<=0],
              'reversal',[k for k,v in costs.items() if v<=0 and previous.get(k,0)>0],
              'errors',sorted(errors(truth,w) for w in new),flush=True)
        previous = costs


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    report(Path(sys.argv[1]))
