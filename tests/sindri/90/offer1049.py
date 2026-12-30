# SPDX-License-Identifier: GPL-3.0-or-later
"""Offline conditional ranking with an extra word from archived projections."""
from pathlib import Path
from tempfile import TemporaryDirectory
import sys

from locate1032 import metrics
from pool1048 import (records, sha256, PINS, SimpleNamespace, errors, packed, observe,
                      render, shifts, full, contest, three, get)


def run(root,d,fresh,cache,folder):
    assert sha256((root/'core.py').read_bytes()).hexdigest()==(
        '2354324ab8ecaeb9c663031332b39dc9a46ced3e185b98884c632ff48e6e4871')
    sys.path[:0] = [str(root),str(root/'third_party/m110-modem/test/harris')]
    import core
    for key,bits,v,_ in records(fresh):
        seed,kind = key.split('-')
        args = SimpleNamespace(seed=int(seed),sigma=30000,truth=packed(bits))
        raw = dict(core.signals(render(root,d,args.truth,()),args))[kind]
        assert core.sha(raw)[:16]==PINS[key]
        rawset = [raw]
        stock,half = metrics(fresh,folder,key)
        assert stock.tolist()==v.tolist()
        extra = packed(observe(half.tolist(),1920)[0])
        traces = [stock.tolist()]
        if kind=='noise':
            for i,(_,signal,clips) in enumerate(shifts(raw,(.25,-.25)),1):
                assert not clips
                rawset.append(signal)
                traces.append(get(root,d,None,signal,cache/f'{seed}-{i}',args.truth,False))
        bases = [packed(observe(t,1920)[0]) for t in traces]
        groups = [three(t[:3840]) for t in traces]
        words = list(dict.fromkeys(bases+[word for group,_ in groups for word in group]))
        old = len(words)
        if extra not in words:
            words.append(extra)
        waves = [full(render(root,d,w,())) for w in words]
        indices = []
        for r in rawset:
            y = full(r)
            if kind=='noise':
                prev,_ = contest(y,waves[:old])
                assert prev==(7 if seed=='10030101' else 5)
            winner,votes = contest(y,waves)
            indices.append(winner)
        tied = any(flag for _,flag in groups)
        print(key,'size',old,len(words),'extra index',words.index(extra),
              'errors',len(errors(args.truth,extra)),'tie',tied,
              'before tie check',indices,flush=True)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    with TemporaryDirectory() as d:
        run(Path(sys.argv[1]).resolve(),Path(d),*map(Path,sys.argv[2:]))
