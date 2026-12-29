"""Track unrestricted survivor prefixes against pinned rolling decisions."""
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

from metric916 import build, contrast, encode, limit, read, replay

EDGES = [(s,b,(s >> 1) | (b << 5), (v & 0x5b).bit_count()%2, (v & 0x79).bit_count()%2)
         for s in range(64) for b in range(2) for v in [s | (b<<6)]]


def trace(truth, v, targets=(659,661)):
    # Offset all costs by the truth branch cost. On a tie the lower state wins.
    costs, words = [0]+[10**9]*63, [0]*64
    emitted, log = [], {}
    coded = list(encode(truth))
    for j in range(len(truth)+34):
        u,w = v[2*j:2*j+2]
        ref = sum(a*b for a,b in zip((u,w),coded[2*j:2*j+2]))
        nxt, paths = [10**9]*64,[0]*64
        for s,b,t,x,y in EDGES:
            if costs[s] == 10**9:
                continue
            d = costs[s]+2*(x*u+y*w-ref)
            if d < nxt[t]:
                nxt[t] = d
                paths[t] = words[s] | (b<<j)
        costs,words = nxt,paths
        best = costs.index(min(costs))
        if j >= 34 and (words[best]>>(j-34))&1 != truth[j-34]:
            emitted.append(j-34)
        if min(targets)+34 <= j <= len(truth)-1:
            flags = tuple((words[best]>>i)&1 != truth[i] for i in targets)
            if j <= max(targets)+34 or flags != last or j == len(truth)-1:
                bad = tuple(i for i in range(j+1) if (words[best]>>i)&1 != truth[i])
                log[j] = (costs[best],best,costs.count(costs[best]),bad)
            last = flags
    return sorted(i^7 for i in emitted), log


def run(exe, cache):
    for name,cap in [('noise',96),('intact',89)]:
        truth,v = read(cache,name)
        first = set(range(1260,1350))
        diff = set(contrast(truth))
        masks = [set(),first,diff,first-diff]
        rows = [limit(v,cap,m) for m in masks]
        for label,row,expected in zip(('stock','first','differing','shared'), rows,
                                      replay(exe,truth,rows),strict=True):
            bad,log = trace(truth,row)
            assert bad == expected
            print(name,label,bad,log)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    with TemporaryDirectory() as tmp:
        run(build(Path(sys.argv[1]).resolve(),Path(tmp)),Path(sys.argv[2]))
