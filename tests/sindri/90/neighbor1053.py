# SPDX-License-Identifier: GPL-3.0-or-later
"""Selected one-bit challenges on the seven-error 1048 Playback attractor."""
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from itertools import combinations
from halves1045 import contrast
from offer1049 import (records, sha256, PINS, SimpleNamespace, packed, observe, metrics,
                       render, shifts, full, contest, three, get)


def anchors(root,d,fresh,cache,folder):
    assert sha256((root/'core.py').read_bytes()).hexdigest()==(
        '2354324ab8ecaeb9c663031332b39dc9a46ced3e185b98884c632ff48e6e4871')
    sys.path[:0] = [str(root),str(root/'third_party/m110-modem/test/harris')]
    import core
    key = '10030101-noise'
    (bits,v), = [(bits,v) for name,bits,v,_ in records(fresh) if name==key]
    a = SimpleNamespace(seed=10030101,sigma=30000,truth=packed(bits))
    raw = dict(core.signals(render(root,d,a.truth,()),a))['noise']
    assert core.sha(raw)[:16]==PINS[key]
    stock,half = metrics(fresh,folder,key)
    assert stock.tolist()==v.tolist()
    traces = [stock.tolist()]
    pcm = [full(raw)]
    for i,(_,signal,clips) in enumerate(shifts(raw,(.25,-.25)),1):
        assert not clips
        pcm.append(full(signal))
        traces.append(get(root,d,None,signal,cache/f'{a.seed}-{i}',a.truth,False))
    groups = [three(t[:3840]) for t in traces]
    assert not any(t for _,t in groups)
    rolling = [packed(observe(t,1920)[0]) for t in traces]
    words = list(dict.fromkeys(rolling+[w for group,_ in groups for w in group]))
    extra = packed(observe(half.tolist(),1920)[0])
    assert len(words)==12 and extra==a.truth and extra not in words
    waves = [full(render(root,d,w,())) for w in words+[extra]]
    for y in pcm:
        assert contest(y,waves[:-1])[0]==7 and contest(y,waves)[0]==12
    wrong = words[7]
    sites = [i for i in range(1920) if (wrong[i//8]^extra[i//8])>>(i%8)&1]
    assert len(sites)==7
    return pcm,sites,[(wrong,waves[7]),(extra,waves[12])]


def run(root,d,fresh,cache,folder,width=1):
    pcm,sites,pair = anchors(root,d,fresh,cache,folder)
    print('sites',sites)
    for label,(word,wave) in zip(('wrong','exact'),pair):
        wins = []
        for subset in combinations(sites,width):
            alt = full(render(root,d,word,subset))
            gaps = [contrast(y,alt,wave) for y in pcm]
            assert all(g is not None for g in gaps)
            margins = [min(g) for g in gaps]
            print(label,subset,[round(x*1e6,4) for x in margins],flush=True)
            if min(margins)>0:
                wins.append(subset)
        print(label,'wins',wins,flush=True)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    with TemporaryDirectory() as tmp:
        run(Path(sys.argv[1]).resolve(),Path(tmp),*map(Path,sys.argv[2:]))
