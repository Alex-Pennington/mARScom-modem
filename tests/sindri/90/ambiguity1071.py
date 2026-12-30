# SPDX-License-Identifier: GPL-3.0-or-later
"""Is a common-erasure error an indistinguishable path or a different choice?"""
from timing1070 import (sys,Path,Random,erase,pinned,errors,symmetric)
from feedback1023 import encode
from repeat1059 import unpacked
import numpy as np


def alternatives(truth,start,n):
    # A payload XOR has the same encoded difference from any reference.
    # Check the actual reference, not just the generator impulse.
    bits = unpacked(truth)
    original = list(encode(bits))
    lo,hi = 2*start,2*(start+n)
    assert hi+12<=len(original)
    equivalent = set()
    for mask in range(1<<n):
        value = int.from_bytes(truth,'little')^(mask<<start)
        word = value.to_bytes(len(truth),'little')
        coded = list(encode(unpacked(word)))
        if coded[:lo]==original[:lo] and coded[hi:]==original[hi:]:
            equivalent.add(word)
    return equivalent


def weak(data,start,n):
    out = [a.copy() for a in data]
    for a in out:
        zone = a[2*start:2*(start+n)]
        zone[:] = np.trunc(zone/8).astype(np.int64)
    return out


def distance(truth,word,data):
    a,b = [np.array(list(encode(unpacked(x)))) for x in (truth,word)]
    # Number of differing coordinates with nonzero evidence in any input row.
    diff = a!=b
    support = np.any(np.stack(data)[:,:len(diff),:]!=0,axis=(0,2))
    return int(diff.sum()),int((diff & support).sum())


def report(folder):
    start = 657
    for seed in (10500101,10500102):
        truth = Random(seed).randbytes(240)
        data = pinned(folder,f'{seed}-0')
        for n in (3,6,7,8):
            equiv = alternatives(truth,start,n)
            assert len(equiv)==1<<max(0,n-6)
            for fn in (erase,weak):
                inputs = fn(data,start,n)
                _,words,_ = symmetric(*inputs)
                print(seed,n,fn.__name__,len(equiv),
                      sorted((errors(truth,w),w in equiv,distance(truth,w,inputs))
                             for w in words),flush=True)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    report(Path(sys.argv[1]))
