# SPDX-License-Identifier: GPL-3.0-or-later
"""Test fixed winner membership when one repeat cannot be projected."""
from project1062 import (Path,sys,TemporaryDirectory,capture,packed,observe,three,
                         sha256,rolling,metrics,unpacked,project)
from paths1060 import paths
from itertools import combinations


def run(root,d,old,more,fresh,folder):
    assert sha256((root/'core.py').read_bytes()).hexdigest()==(
        '2354324ab8ecaeb9c663031332b39dc9a46ced3e185b98884c632ff48e6e4871')
    sys.path[:0] = [str(root),str(root/'third_party/m110-modem/test/harris')]
    import core
    for seed in (10030101,10500102,10030102,10500101):
        traces,_,truth = capture(root,d,old,more,fresh,seed)
        groups = [three(t[:3840]) for t in traces]
        assert not any(t for _,t in groups)
        stock_paths = [observe(t,1920)[0] for t in traces]+[unpacked(w) for g,_ in groups for w in g]
        src = (old,folder,f'{seed}-noise','') if seed<10500000 else (fresh,fresh,f'{seed}-0','.cache')
        stock,half = metrics(*src,return_rows=True)
        assert packed(rolling(stock))==packed(stock_paths[0]) and packed(rolling(half))==truth
        count,values = paths(stock_paths)
        assert count=={10030101:190,10500102:10,10030102:126,10500101:7}[seed]
        words = [x.to_bytes(240,'little') for x in values]
        pairs = dict(zip(combinations(range(4),2),
                         map(packed,project(stock,half,2)),strict=True))
        pool = list(dict.fromkeys(words+list(pairs.values())))
        assert pool.index(truth)=={10030101:192,10500102:7,10030102:29,10500101:1}[seed]
        challengers = [('exact',truth)]
        if seed==10030101:
            assert sum((a^b).bit_count() for a,b in zip(pool[191],truth))==1
            challengers.append(('wrong',pool[191]))
        for name,target in challengers:
            support = [c for c,w in pairs.items() if w==target]
            keep = [target in words or any(j not in c for c in support) for j in range(4)]
            print(seed,name,'stock',target in words,'support',support,'keep',keep)
            if name=='exact' and not all(keep):
                triples = dict(zip(combinations(range(4),3),
                                   map(packed,project(stock,half,3)),strict=True))
                for j,ok in enumerate(keep):
                    if not ok:
                        w, = [w for c,w in triples.items() if j not in c]
                        print('excluding',j,'triple errors',
                              sum((a^b).bit_count() for a,b in zip(w,truth,strict=True)))


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    with TemporaryDirectory() as tmp:
        run(Path(sys.argv[1]).resolve(),Path(tmp),*map(Path,sys.argv[2:]))
