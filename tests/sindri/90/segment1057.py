# SPDX-License-Identifier: GPL-3.0-or-later
"""One K=7 divergent segment from a stock alternative, without reference bits."""
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from single1056 import (capture,sha256,packed,observe,three,contest,full,render,improving)


def segments(anchor,words):
    ref = int.from_bytes(anchor,'little')
    result = set()
    for word in words:
        assert len(word)==len(anchor)
        diff = ref^int.from_bytes(word,'little')
        current = []
        while diff:
            j = (diff&-diff).bit_length()-1
            diff &= diff-1
            if current and j-current[-1]>6:
                result.add(tuple(current))
                current = []
            current.append(j)
        if current:
            result.add(tuple(current))
    return sorted(result)


def run(root,d,old,more,fresh):
    assert sha256((root/'core.py').read_bytes()).hexdigest()==(
        '2354324ab8ecaeb9c663031332b39dc9a46ced3e185b98884c632ff48e6e4871')
    sys.path[:0] = [str(root),str(root/'third_party/m110-modem/test/harris')]
    import core
    for seed,index in [(10030101,7),(10030102,5),(10500101,1)]:
        traces,pcm,truth = capture(root,d,old,more,fresh,seed)
        groups = [three(t[:3840]) for t in traces]
        assert not any(t for _,t in groups)
        base = [packed(observe(t,1920)[0]) for t in traces]
        words = list(dict.fromkeys(base+[w for group,_ in groups for w in group]))
        waves = [full(render(root,d,w,())) for w in words]
        assert all(contest(y,waves)[0]==index for y in pcm)
        anchor = bytearray(words[index])
        if seed==10030101:
            for j in (668,669):
                anchor[j//8] ^= 1<<(j%8)
        moves = segments(anchor,words)
        assert len(moves)<=64
        # Single-site moves already failed on these exact anchors in 1056.
        multi = [g for g in moves if len(g)>1]
        wins = improving(root,d,pcm,anchor,multi)
        diff = int.from_bytes(anchor,'little')^int.from_bytes(truth,'little')
        sites = {i for i in range(diff.bit_length()) if diff>>i&1}
        available = set().union(*moves)
        print(seed,'segments',len(moves),'multi',len(multi),'missing',sorted(sites-available),
              'distance',min(len(sites.symmetric_difference(g)) for g in moves),
              'wins',[(g,len(sites.symmetric_difference(g))) for g in wins],flush=True)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    with TemporaryDirectory() as tmp:
        run(Path(sys.argv[1]).resolve(),Path(tmp),*map(Path,sys.argv[2:]))
