# SPDX-License-Identifier: GPL-3.0-or-later
"""Negative control only. Can strict PCM preference detect missing truth?"""
from pathlib import Path
from random import Random
import sys
from tempfile import TemporaryDirectory

from ties1051 import (complete, sha256, records, packed, observe, render, full, contest,
                      three, SimpleNamespace, PINS, errors, metrics)
from quarter957 import shifts


def challenge(root,d,seed,signals,words,truth):
    words = list(dict.fromkeys(words))
    assert truth in words and len(words)>2
    waves = [full(render(root,d,w,())) for w in words]
    k = words.index(truth)
    assert all(contest(full(signal),waves)[0]==k for signal in signals)
    waves.pop(k)
    words.pop(k)
    counts = [len(errors(truth,w)) for w in words]
    assert min(counts)>0
    indices = [contest(full(signal),waves)[0] for signal in signals]
    print(seed,'wrong options',counts,'preferences',
          [None if j is None else counts[j] for j in indices],flush=True)
    return indices.count(None)


def run(root,d,cache,folder,fresh):
    assert sha256((root/'core.py').read_bytes()).hexdigest()==(
        '2354324ab8ecaeb9c663031332b39dc9a46ced3e185b98884c632ff48e6e4871')
    sys.path.insert(0,str(root))
    import core
    abstain = 0
    for key,bits,v,_ in records(cache):
        if not key.endswith('-intact'):
            continue
        seed = int(key.split('-')[0])
        _,paths = complete(v[:3840].tolist())
        assert len(paths)==5
        stock,half = metrics(cache,folder,key)
        rolling = [packed(observe(t.tolist(),1920)[0]) for t in (stock,half)]
        args = SimpleNamespace(seed=seed,sigma=30000,truth=packed(bits))
        pcm = dict(core.signals(render(root,d,args.truth,()),args))['intact']
        assert core.sha(pcm)[:16]==PINS[key]
        words = list(map(packed,paths))
        assert rolling==[words[0]]*2
        abstain += challenge(root,d,seed,[pcm],words,args.truth)

    for seed,size in [(10500101,5),(10500102,8)]:
        args = SimpleNamespace(seed=seed,sigma=30000,truth=Random(seed).randbytes(240))
        raw = dict(core.signals(render(root,d,args.truth,()),args))['noise']
        pcm = [raw]
        for _,signal,clips in shifts(raw,(.25,-.25)):
            assert not clips
            pcm.append(signal)
        rolling,terminal = [],[]
        for i,y in enumerate(pcm):
            key = f'{seed}-{i}'
            stock,half = metrics(fresh,fresh,key,'.cache')
            v = stock.tolist()
            rolling.append(packed(observe(v,1920)[0]))
            assert (fresh/(key+'.pin')).read_bytes()==sha256(y).digest()+rolling[-1]
            group,tied = three(v[:3840])
            assert not tied
            terminal.extend(group)
            if i==0:
                extra = packed(observe(half.tolist(),1920)[0])
        words = rolling+terminal+[extra]
        assert len(pcm)==3 and len(set(words))==size
        abstain += challenge(root,d,seed,pcm,words,args.truth)
    print('abstained',abstain,'of 8','pass' if abstain==8 else 'reject')


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    with TemporaryDirectory() as tmp:
        run(Path(sys.argv[1]).resolve(),Path(tmp),*map(Path,sys.argv[2:]))
