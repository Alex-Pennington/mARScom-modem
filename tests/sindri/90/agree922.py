"""Measure unanimity of the 64 retained paths at fixed-lag payload decisions."""
from pathlib import Path
import struct
import sys

from metric916 import encode
from prefix918 import EDGES


def load(path):
    data = path.read_bytes()
    truth = [(x>>j)&1 for x in data[:240] for j in range(8)]
    return truth,struct.unpack(f'{len(data)-240}b',data[240:])


def analyze(truth,v):
    costs, words = [0]+[10**9]*63, [0]*64
    unsettled, last, emitted, unanimous, votes = set(),{},set(),set(),{}
    coded = list(encode(truth))
    for j in range(len(v)//2):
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
        if j < 34:
            continue
        assert max(costs)<10**9
        i = j-34
        if i < len(truth):
            best = costs.index(min(costs))
            if ((words[best]>>i)&1) != truth[i]:
                emitted.add(i)
            disagree = sum(((p>>i)&1)!=truth[i] for p in words)
            if disagree not in (0,64):
                unsettled.add(i)
                last[i] = None
            if i in (659,661):
                votes[i] = disagree
        for k in tuple(unsettled):
            if all(((p^words[0])>>k)&1 == 0 for p in words):
                last[k] = j-k-34
                unsettled.remove(k)
                if ((words[0]>>k)&1) != truth[k]:
                    unanimous.add(k)
    assert not unsettled
    return emitted,last,unanimous,votes


def run(long,short):
    for name in ('noise','intact'):
        a,b = load(long/name),load(short/name)
        assert a[0]==b[0] and (len(a[1]),len(b[1]))==(4680,4500)
        for cut,params in zip(('long','short'),(a,b),strict=True):
            bad,wait,late_wrong,votes = analyze(*params)
            assert bad == ({659,661} if (name,cut)==('noise','short') else set())
            print(name,cut,'bad',sorted(bad),'open',len(wait),'correct',len(wait.keys()-bad),
                  'late wrong',sorted(late_wrong),'max',max(wait.values(),default=0),
                  'votes',votes,'extra',[wait.get(i,0) for i in (659,661)])


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    run(*map(Path,sys.argv[1:]))
