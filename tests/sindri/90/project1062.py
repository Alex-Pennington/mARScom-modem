# SPDX-License-Identifier: GPL-3.0-or-later
"""Paired and triple repeat projections on saved native trajectories."""
from itertools import combinations
from repeat1059 import (Path,sys,TemporaryDirectory,capture,packed,observe,three,
                        sha256,rolling,metrics,bound,unpacked)


def project(stock,half,n):
    for cols in combinations(range(4),n):
        mix = stock.copy()
        mix[:,cols] = half[:,cols]
        yield rolling(mix)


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
        ref = unpacked(truth)
        base = bound(ref,paths)
        assert (base[0],len(base[2]))==((7,13) if seed==10030101 else (0,0))
        for n in (2,3):
            additions = list(project(stock,half,n))
            scores = [bound(ref,paths+[x]) for x in additions]
            union = bound(ref,paths+additions)
            assert all(set(r[2])<=set(base[2]) for r in scores+[union])
            print(seed,n,'errors',[sum(a!=b for a,b in zip(ref,w)) for w in additions],
                  'bounds',[r[0] for r in scores],'missing',[len(r[2]) for r in scores],
                  'sizes',[r[1] for r in scores],'union',union,flush=True)
            if seed==10030101 and n==2:
                need_three = all(r[0] for r in scores)
            if not need_three:
                break


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    with TemporaryDirectory() as tmp:
        run(Path(sys.argv[1]).resolve(),Path(tmp),*map(Path,sys.argv[2:]))
