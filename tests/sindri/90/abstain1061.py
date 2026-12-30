# SPDX-License-Identifier: GPL-3.0-or-later
"""Challenge recombination when every path is wrong. No receiver effects."""
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from paths1060 import (capture,sha256,packed,observe,three,render,paths,unpacked,choose)


def run(root,d,old,more,fresh):
    assert sha256((root/'core.py').read_bytes()).hexdigest()==(
        '2354324ab8ecaeb9c663031332b39dc9a46ced3e185b98884c632ff48e6e4871')
    sys.path[:0] = [str(root),str(root/'third_party/m110-modem/test/harris')]
    import core
    for seed in (10030101,10500102):
        traces,pcm,truth = capture(root,d,old,more,fresh,seed)
        groups = [three(t[:3840]) for t in traces]
        assert not any(t for _,t in groups)
        rolling = [packed(observe(t,1920)[0]) for t in traces]
        words = list(dict.fromkeys(rolling+[w for group,_ in groups for w in group]))
        if seed==10030101:
            extra = bytearray(words[7])
            for j in (668,669):
                extra[j//8] ^= 1<<(j%8)
            pools = [(words,190),(words+[extra],200)]
        else:
            pools = [(words,10)]
        cache = {}
        for pool,size in pools:
            n,values = paths([unpacked(w) for w in pool])
            assert n==size
            ref = int.from_bytes(truth,'little')
            if seed==10500102:
                values.remove(ref)
            assert ref not in values
            for x in values:
                if x not in cache:
                    cache[x] = render(root,d,x.to_bytes(240,'little'),())
            waves = [cache[x] for x in values]
            indices = [choose(y,waves) for y in pcm]
            print(seed,len(values),'distinct renders',len(cache),'winners',indices,
                  'errors',[None if i is None else (values[i]^ref).bit_count()
                            for i in indices],flush=True)
            del waves


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    with TemporaryDirectory() as tmp:
        run(Path(sys.argv[1]).resolve(),Path(tmp),*map(Path,sys.argv[2:]))
