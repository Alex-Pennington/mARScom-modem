# SPDX-License-Identifier: GPL-3.0-or-later
"""Blind adjacent flips using only the stock timing pool and PCM for selection."""
from pathlib import Path
from random import Random
import sys
from tempfile import TemporaryDirectory
from neighbor1053 import (contrast, sha256, PINS, SimpleNamespace, packed, observe,
                          render, shifts, full, contest, three, get)


def disputed(words):
    assert len({len(w) for w in words})==1
    masks = [int.from_bytes(w,'little') for w in words]
    different = 0
    for x in masks:
        different |= x^masks[0]
    pairs = different & (different>>1)
    return [j for j in range(pairs.bit_length()) if pairs>>j&1]


def select(root,d,traces,pcm):
    groups = [three(t[:3840]) for t in traces]
    assert not any(t for _,t in groups)
    rolling = [packed(observe(t,1920)[0]) for t in traces]
    words = list(dict.fromkeys(rolling+[w for group,_ in groups for w in group]))
    waves = [full(render(root,d,w,())) for w in words]
    choices = [contest(y,waves)[0] for y in pcm]
    indices = disputed(words)
    if choices[0] is None or len(set(choices))!=1 or len(indices)>64:
        return indices,None,[],[]
    i = choices[0]
    wins = []
    for j in indices:
        alt = full(render(root,d,words[i],(j,j+1)))
        gaps = [contrast(y,alt,waves[i]) for y in pcm]
        if all(g is not None and min(g)>0 for g in gaps):
            wins.append(j)
    return indices,words[i],wins,choices


def capture(root,d,old,more,fresh,seed):
    import core
    args = SimpleNamespace(seed=seed,sigma=30000,truth=Random(seed).randbytes(240))
    raw = dict(core.signals(render(root,d,args.truth,()),args))['noise']
    signals = [raw]
    for _,signal,clips in shifts(raw,(.25,-.25)):
        assert not clips
        signals.append(signal)
    assert len(signals)==3
    traces = []
    for i,y in enumerate(signals):
        key = f'{seed}-{i}'
        if seed<10500000 and i:
            traces.append(get(root,d,None,y,more/key,args.truth,False))
            continue
        if seed<10500000:
            name = f'{seed}-noise'
            assert core.sha(raw)[:16]==PINS[name]
            data = (old/name).read_bytes()
        else:
            data = (fresh/(key+'.cache')).read_bytes()
        assert data[:240]==args.truth and len(data)==23640
        v = [x-256 if x>=128 else x for x in data[240:4920]]
        if seed>=10500000:
            assert (fresh/(key+'.pin')).read_bytes()==sha256(y).digest()+packed(observe(v,1920)[0])
        traces.append(v)
    return traces,list(map(full,signals)),args.truth


def run(root,d,old,more,fresh):
    assert sha256((root/'core.py').read_bytes()).hexdigest()==(
        '2354324ab8ecaeb9c663031332b39dc9a46ced3e185b98884c632ff48e6e4871')
    sys.path[:0] = [str(root),str(root/'third_party/m110-modem/test/harris')]
    import core
    for seed in (10030101,10030102,10500101,10500102):
        traces,pcm,truth = capture(root,d,old,more,fresh,seed)
        pairs,word,wins,choices = select(root,d,traces,pcm)
        if word is None:
            print(seed,len(pairs),'unresolved',flush=True)
            continue
        mask = int.from_bytes(word,'little')^int.from_bytes(truth,'little')
        print(seed,len(pairs),'includes 668',668 in pairs,'indices',choices,
              'before',mask.bit_count(),'wins',[(j,(mask^(3<<j)).bit_count()) for j in wins],
              flush=True)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    with TemporaryDirectory() as tmp:
        run(Path(sys.argv[1]).resolve(),Path(tmp),*map(Path,sys.argv[2:]))
