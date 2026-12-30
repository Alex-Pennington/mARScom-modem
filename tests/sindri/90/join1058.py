# SPDX-License-Identifier: GPL-3.0-or-later
"""Exact minimum payload errors when switching donors at common encoder states."""
from pathlib import Path
from tempfile import TemporaryDirectory
import sys
from neighbor1053 import (records, packed, observe, metrics, render, shifts, three,
                          get, SimpleNamespace, sha256, PINS)


def bound(truth,words):
    assert words and all(len(w)==len(truth) for w in words)
    states = [0]*len(words)
    reference = 0
    missing = []
    costs = {0:(0,1)}
    for j,bit in enumerate(truth):
        edges = {(s,w[j]) for s,w in zip(states,words)}
        if (reference,bit) not in edges:
            missing.append(j)
        reference = (reference>>1)|(bit<<5)
        states = [(s>>1)|(w[j]<<5) for s,w in zip(states,words)]
        nxt = {}
        for s,b in edges:
            t = (s>>1)|(b<<5)
            cost,n = costs[s]
            alt = cost+(b!=bit)
            best,count = nxt.get(t,(len(truth)+1,0))
            nxt[t] = min(best,alt),count+n
        costs = nxt
    low = min(c for c,n in costs.values())
    assert (low==0)==(not missing)
    return low,sum(n for c,n in costs.values()),missing


def run(root,d,old,more,folder):
    assert sha256((root/'core.py').read_bytes()).hexdigest()==(
        '2354324ab8ecaeb9c663031332b39dc9a46ced3e185b98884c632ff48e6e4871')
    sys.path[:0] = [str(root),str(root/'third_party/m110-modem/test/harris')]
    import core
    for key,bits,v,_ in records(old):
        if not key.endswith('-noise'):
            continue
        seed = int(key.split('-')[0])
        args = SimpleNamespace(seed=seed,truth=packed(bits),sigma=30000)
        raw = dict(core.signals(render(root,d,args.truth,()),args))['noise']
        assert core.sha(raw)[:16]==PINS[key]
        stock,half = metrics(old,folder,key)
        assert stock.tolist()==v.tolist()
        traces = [stock.tolist()]
        for i,(_,y,clips) in enumerate(shifts(raw,(.25,-.25)),1):
            assert not clips
            traces.append(get(root,d,None,y,more/f'{seed}-{i}',args.truth,False))
        groups = [three(t[:3840]) for t in traces]
        assert not any(t for _,t in groups)
        base = [packed(observe(t,1920)[0]) for t in traces]
        words = list(dict.fromkeys(base+[w for group,_ in groups for w in group]))
        anchor = bytearray(words[7 if seed==10030101 else 5])
        if seed==10030101:
            for j in (668,669):
                anchor[j//8] ^= 1<<(j%8)
        extra = packed(observe(half.tolist(),1920)[0])
        assert extra==args.truth
        for label,donors in [('stock',words),('anchor',words+[anchor]),('extra',words+[anchor,extra])]:
            unpacked = [[x>>j&1 for x in w for j in range(8)] for w in donors]
            result = bound(bits,unpacked)
            print(seed,label,*result)
            if label=='extra' or seed==10030102:
                assert result[0]==0


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    with TemporaryDirectory() as tmp:
        run(Path(sys.argv[1]).resolve(),Path(tmp),*map(Path,sys.argv[2:]))
