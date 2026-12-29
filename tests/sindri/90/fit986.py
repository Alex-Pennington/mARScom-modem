"""Joint local scoring with fixed exterior and six explicit return steps."""
from pathlib import Path
import sys
import numpy as np

from conditional975 import step
from parity984 import encode, rows


def enumeration():
    # Every 14-bit XOR relative to stock, followed by six unchanged bits.
    patterns = np.arange(1 << 14, dtype=np.int32)
    code = np.empty((len(patterns), 40), dtype=np.int32)
    state = 0
    for j in range(20):
        state = ((state << 1) | ((patterns >> j) & 1)) & 127
        for i, taps in enumerate(((0,2,3,5,6),(0,1,2,3,6))):
            code[:,2*j+i] = sum((state >> tap) & 1 for tap in taps) % 2
    assert np.all((state & 63) == 0)
    return code, ((patterns >> 6) & 1)*2 + ((patterns >> 7) & 1)


def fit(word, j, v, code, labels):
    start, stop = j-6, j+14
    assert start >= 6 and stop <= len(word)
    ref = np.array(list(encode(word))[2*start:2*stop], dtype=np.int32)
    costs = (code ^ ref) @ (2*np.array(v[2*start:2*stop], dtype=np.int32))
    initial = sum(word[start-6+k] << k for k in range(6))
    result = []
    for mask in range(4):
        states = [float('inf')]*64
        states[initial] = 0
        for i in range(start,stop):
            fixed = None
            if i in (j,j+1):
                fixed = word[i] ^ ((mask >> (j+1-i)) & 1)
            elif i >= stop-6:
                fixed = word[i]
            states = step(states,v,i,fixed)
        assert sum(np.isfinite(states)) == 1
        assert min(states) == costs[labels == mask].min()
        result.append(min(states))
    return [x-min(result) for x in result], int((costs == costs.min()).sum())


def run(log, dirs):
    code, labels = enumeration()
    for key,j,a,b,ref,_,_,word,v in rows(log,dirs):
        if a or b:
            continue
        costs,n = fit(word,j,v,code,labels)
        win = costs.index(0) if costs.count(0) == 1 else 0
        print(key,j,ref,costs,n,win,(win & ref).bit_count(),(win & ~ref).bit_count())


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    run(Path(sys.argv[1]), list(map(Path,sys.argv[2:])))
