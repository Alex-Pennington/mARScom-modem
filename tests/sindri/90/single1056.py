# SPDX-License-Identifier: GPL-3.0-or-later
"""Re-examine disputed singleton changes after the only successful pair move."""
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from dispute1055 import (capture,sha256,packed,observe,three,contest,full,render,contrast)


def sites(words):
    assert len({len(w) for w in words})==1
    bits = [int.from_bytes(w,'little') for w in words]
    return [i for i in range(8*len(words[0])) if any((x^bits[0])>>i&1 for x in bits)]


def runs(indices):
    blocks = []
    for i in indices:
        if not blocks or i!=blocks[-1][-1]+1:
            blocks.append([])
        blocks[-1].append(i)
    return blocks


def improving(root,d,pcm,anchor,groups):
    wave = full(render(root,d,anchor,()))
    wins = []
    for group in groups:
        alt = full(render(root,d,anchor,group))
        gaps = [contrast(y,alt,wave) for y in pcm]
        if all(g is not None and min(g)>0 for g in gaps):
            wins.append(group)
    return wins


def run(root,d,old,more,fresh):
    assert sha256((root/'core.py').read_bytes()).hexdigest()==(
        '2354324ab8ecaeb9c663031332b39dc9a46ced3e185b98884c632ff48e6e4871')
    sys.path[:0] = [str(root),str(root/'third_party/m110-modem/test/harris')]
    import core
    for seed,index in [(10030101,7),(10030102,5),(10500101,1)]:
        traces,pcm,truth = capture(root,d,old,more,fresh,seed)
        options = [three(t[:3840]) for t in traces]
        assert not any(t for _,t in options)
        base = [packed(observe(t,1920)[0]) for t in traces]
        words = list(dict.fromkeys(base+[w for group,_ in options for w in group]))
        waves = [full(render(root,d,w,())) for w in words]
        assert all(contest(y,waves)[0]==index for y in pcm)
        # Use the frozen 1055 result, no repeat of its pair search.
        anchor = bytearray(words[index])
        if seed==10030101:
            for j in (668,669):
                anchor[j//8] ^= 1<<(j%8)
        diff = int.from_bytes(anchor,'little')^int.from_bytes(truth,'little')
        assert diff.bit_count()==(5 if seed==10030101 else 0)
        indices = sites(words)
        if len(indices)>96:
            print(seed,len(indices),'over budget')
            continue
        wins = improving(root,d,pcm,anchor,[[j] for j in indices])
        def report(label,groups):
            print(seed,len(indices),label,[(g,(diff^sum(1<<j for j in g)).bit_count())
                                          for g in groups],flush=True)
        report('singles',wins)
        if not wins:
            blocks = [g for g in runs(indices) if len(g)>1]
            print(seed,'multi-bit runs',[(g[0],g[-1]) for g in blocks])
            report('runs',improving(root,d,pcm,anchor,blocks))


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    with TemporaryDirectory() as tmp:
        run(Path(sys.argv[1]).resolve(),Path(tmp),*map(Path,sys.argv[2:]))
