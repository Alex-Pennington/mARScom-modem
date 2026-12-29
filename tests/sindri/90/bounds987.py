"""Oracle exterior states around the free 14-bit interval in 986."""
from pathlib import Path
import sys

from count941 import metric
from metric916 import encode
from fit986 import enumeration, fit, rows
from split979 import cases, read


def trial(truth, word, v, j, code, labels):
    start, stop = j-6, j+8
    left = slice(start-6,start)
    right = slice(stop,stop+6)
    ref = 2*(truth[j]^word[j])+(truth[j+1]^word[j+1])
    winners = []
    for side in range(4):
        template = word.copy()
        if side & 1:
            template[left] = truth[left]
        if side & 2:
            template[right] = truth[right]
        assert template[start:stop] == word[start:stop]
        gaps, n = fit(template,j,v,code,labels)
        winners.append([i for i,x in enumerate(gaps) if x == 0])
    # Full 1920-bit costs with true exterior and every possible local XOR.
    # Encode the mask relative to truth, so zero is the exact payload.
    weights = [2*x*(1-2*b) for x,b in zip(v[:3840],encode(truth),strict=True)]
    costs = code @ weights[2*start:2*(stop+6)]
    best = int(costs.argmin())
    rival = truth.copy()
    for k in range(14):
        rival[start+k] ^= (best >> k) & 1
    assert metric(rival,v[:3840])-metric(truth,v[:3840]) == costs[best]
    assert sorted({int(labels[k])^ref for k in (costs == costs.min()).nonzero()[0]}) == winners[-1]
    assert all(int(costs[labels == (mask^ref)].min()-costs[best]) == gaps[mask] for mask in range(4))
    return ref, winners, gaps[ref], int(-costs[best]), best.bit_count()


def run(log, dirs):
    code, labels = enumeration()
    refs = {key:read(folder,key)[0] for folder,key in cases(*dirs)}
    for key,j,a,b,ref,_,_,word,v in rows(log,dirs):
        if a or b:
            continue
        result = trial(refs[key],word,v,j,code,labels)
        assert ref == result[0]
        print(key,j,*result)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    run(Path(sys.argv[1]), list(map(Path,sys.argv[2:])))
