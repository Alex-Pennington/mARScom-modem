# SPDX-License-Identifier: GPL-3.0-or-later
"""Contrast the selected path and truth on exactly its supporting projections."""
from itertools import combinations
from ambiguity1071 import (np,encode,unpacked,pinned,Random,erase,weak,symmetric,
                           Path,sys,errors)
from symmetric1068 import rolling,packed


def donors(data):
    stock,half,quarter = data
    for n in (2,3):
        for c in combinations(range(4),n):
            rows = stock.copy()
            rows[:,c] = half[:,c]
            yield ''.join(map(str,c)),c,rows
    for j in range(4):
        rows = quarter.copy()
        rows[:,j] = stock[:,j]
        yield 'q'+str(j),tuple(k for k in range(4) if k!=j),rows


def gaps(truth,word,rows):
    ref,hyp = [np.array(list(encode(unpacked(w))),dtype=np.int64) for w in (truth,word)]
    v = np.clip(rows.sum(1),-127,127)[:len(ref)]
    delta = 2*(hyp-ref)*v
    def cost(bits):
        return sum(127+(2*b-1)*max(-127,min(127,sum(map(int,r))))
                   for b,r in zip(bits.tolist(),rows))
    assert int(delta.sum())==cost(hyp)-cost(ref)
    inside = delta[2*657:2*664].sum()
    return int(inside),int(delta.sum()-inside)


def report(folder):
    for seed in (10500101,10500102):
        truth = Random(seed).randbytes(240)
        data = pinned(folder,f'{seed}-0')
        for fn in ([erase] if seed==10500101 else [erase,weak]):
            inputs = fn(data,657,7)
            word, = symmetric(*inputs)[1]
            assert errors(truth,word)==(1 if seed==10500101 else 3)
            support = []
            for name,c,rows in donors(inputs):
                if packed(rolling(rows))!=word:
                    continue
                support.append(c)
                a,b = gaps(truth,word,rows)
                print(seed,fn.__name__,name,a,b,a+b,flush=True)
                if seed==10500101:
                    assert a==b==0
            assert all(any(j not in c for c in support) for j in range(4))


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    report(Path(sys.argv[1]))
