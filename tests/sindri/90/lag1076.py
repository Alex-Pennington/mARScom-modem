# SPDX-License-Identifier: GPL-3.0-or-later
"""Change traceback lag on saved projections, with a one-bit control."""
from rival1074 import (np,Path,sys,Random,scale,pinned,donors,symmetric,packed,
                       rolling,errors)
from settle1039 import winners


def common(table):
    return set.intersection(*[{w for c,w in table.values() if j not in c}
                              for j in range(4)])


def change(table,word):
    c,old = table['01']
    bits = bytearray(old)
    bits[637//8] ^= (old[637//8]^word[637//8]) & (1<<(637%8))
    return {**table,'01':(c,bytes(bits))}


def report(folder):
    truth = Random(10500102).randbytes(240)
    data = pinned(folder,'10500102-0')
    rival = None
    for n in (5,6,8):
        inputs = scale(data,n)
        before,after = {},{}
        for name,c,rows in donors(inputs):
            h = winners(np.clip(rows.sum(1),-127,127).tolist())
            a,b = [[(h[i+lag]>>i)&1 for i in range(1920)] for lag in (34,35)]
            assert a==rolling(rows)
            before[name],after[name] = (c,packed(a)),(c,packed(b))
            if a!=b:
                print(n,name,'changes',[i for i in range(len(a)) if a[i]!=b[i]],
                      'errors',errors(truth,packed(a)),errors(truth,packed(b)))
        assert len(before)==14 and common(before)==symmetric(*inputs)[1]
        if n==5:
            rival, = common(before)-{truth}
            assert errors(truth,rival)==7
        for label,table in [('34',before),('35',after),
                            ('34+bit',change(before,after['01'][1])),
                            ('35-bit',change(after,before['01'][1]))]:
            choices = common(table)
            print(n,label,sorted(errors(truth,w) for w in choices),
                  'same rival',rival in choices,flush=True)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    report(Path(sys.argv[1]))
