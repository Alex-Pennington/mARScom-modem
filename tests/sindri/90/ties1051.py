# SPDX-License-Identifier: GPL-3.0-or-later
"""Count boundary ties before expanding a diagnostic list on 1003 intact PCM."""
from collections import Counter
from hashlib import sha256
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

from count941 import best, histogram, metric, EDGES
from locate1032 import metrics
from full1047 import (records, packed, observe, render, full, contest, three,
                      SimpleNamespace, PINS, errors)


def complete(v,limit=32):
    assert len(v)%2==0 and len(v)>=6
    cutoff = best(v)[2]
    counts = histogram(v,cutoff)
    width = counts.total()
    if width>limit:
        return counts,None
    # Paths ending in one state have identical continuations. A prefix
    # with more than width-1 better or tied predecessors cannot qualify.
    live = [[(0,0)]]+[[] for _ in range(63)]
    for i,(u,w) in enumerate(zip(v[::2],v[1::2],strict=True)):
        nxt = [[] for _ in range(64)]
        for s,bit,t,a,b in EDGES:
            extra = 2*(u*a+w*b)
            nxt[t].extend((cost+extra,path|(bit<<i)) for cost,path in live[s])
        live = [sorted(group)[:width] for group in nxt]
    paths = sorted((c,p) for group in live for c,p in group if c<=cutoff)
    assert Counter(c for c,p in paths)==counts and len({p for c,p in paths})==width
    result = []
    for c,p in paths:
        bits = [p>>j&1 for j in range(len(v)//2)]
        assert metric(bits,v)==c
        result.append(bits)
    return counts,result


def run(root,d,cache,folder):
    assert sha256((root/'core.py').read_bytes()).hexdigest()==(
        '2354324ab8ecaeb9c663031332b39dc9a46ced3e185b98884c632ff48e6e4871')
    sys.path.insert(0,str(root))
    import core
    passed = 0
    for key,bits,v,_ in records(cache):
        if not key.endswith('-intact'):
            continue
        prefix = v[:3840].tolist()
        first,tied = three(prefix)
        counts,paths = complete(prefix)
        assert tied and counts.total()>=4
        print(key,'costs',sorted(counts.items()),'count',counts.total(),flush=True)
        if paths is None:
            print('unresolved above 32')
            continue
        words = list(map(packed,paths))
        assert words[:3]==first
        stock,half = metrics(cache,folder,key)
        assert stock.tolist()==v.tolist()
        rolling = [packed(observe(t.tolist(),1920)[0]) for t in (stock,half)]
        words = list(dict.fromkeys(words+rolling))
        args = SimpleNamespace(seed=int(key.split('-')[0]),sigma=30000,truth=packed(bits))
        pcm = dict(core.signals(render(root,d,args.truth,()),args))['intact']
        assert core.sha(pcm)[:16]==PINS[key]
        waves = [full(render(root,d,w,())) for w in words]
        winner,_ = contest(full(pcm),waves)
        print('rolling indices',[words.index(w) for w in rolling],
              'errors',[len(errors(args.truth,w)) for w in words],'winner',winner)
        passed += int(winner is not None and words[winner]==args.truth)
    print('exact intact preferences',passed,'of 2')


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    with TemporaryDirectory() as tmp:
        run(Path(sys.argv[1]).resolve(),Path(tmp),*map(Path,sys.argv[2:]))
