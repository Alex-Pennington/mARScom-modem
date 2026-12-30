# SPDX-License-Identifier: GPL-3.0-or-later
"""Test which repeat projections supply missing encoder transitions."""
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from dispute1055 import capture,packed,observe,three,sha256
from held1034 import rolling,metrics
from join1058 import bound


def unpacked(word):
    return [x>>j&1 for x in word for j in range(8)]


def run(root,d,old,more,fresh,folder):
    assert sha256((root/'core.py').read_bytes()).hexdigest()==(
        '2354324ab8ecaeb9c663031332b39dc9a46ced3e185b98884c632ff48e6e4871')
    sys.path[:0] = [str(root),str(root/'third_party/m110-modem/test/harris')]
    import core
    for seed in (10030101,10500102,10030102,10500101):
        traces,_,truth = capture(root,d,old,more,fresh,seed)
        groups = [three(t[:3840]) for t in traces]
        assert not any(t for _,t in groups)
        paths = [observe(t,1920)[0] for t in traces]+[unpacked(w) for g,_ in groups for w in g]
        src = (old,folder,f'{seed}-noise','') if seed<10500000 else (fresh,fresh,f'{seed}-0','.cache')
        stock,half = metrics(*src,return_rows=True)
        assert packed(rolling(stock))==packed(paths[0]) and packed(rolling(half))==truth
        additions = []
        for j in range(4):
            mix = stock.copy()
            mix[:,j] = half[:,j]
            additions.append(rolling(mix))
        ref = unpacked(truth)
        results = [bound(ref,paths+extra) for extra in [[],*[[x] for x in additions],additions]]
        print(seed,'donor errors',[sum(a!=b for a,b in zip(ref,w)) for w in additions],
              'bounds',[x[0] for x in results],'all missing',results[-1][2],flush=True)
        if seed in (10030102,10500101):
            assert all(r[0]==0 for r in results)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    with TemporaryDirectory() as tmp:
        run(Path(sys.argv[1]).resolve(),Path(tmp),*map(Path,sys.argv[2:]))
