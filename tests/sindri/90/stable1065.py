# SPDX-License-Identifier: GPL-3.0-or-later
"""Count full projection support and persistent alternatives."""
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
        triples = dict(zip(combinations(range(4),3),
                           map(packed,project(stock,half,3)),strict=True))
        donors = pairs | triples
        stable = set.intersection(*[{w for c,w in donors.items() if j not in c}
                                    for j in range(4)])
        stock_set = set(words)
        new = stable-stock_set
        print(seed,'stock wrong',len(stock_set-{truth}),'added wrong',len(new-{truth}),
              'projection-only wrong',len(stable-{truth}),'exact combined',
              truth in stock_set|stable,'projection-only exact',truth in stable)
        if seed==10030101:
            original = list(dict.fromkeys(packed(w) for w in stock_paths))
            anchor = bytearray(original[7])
            for j in (668,669):
                anchor[j//8] ^= 1<<(j%8)
            size,expanded = paths(stock_paths+[unpacked(anchor)])
            assert size==200
            for n,w in [(1,pool[191]),(5,expanded[170].to_bytes(240,'little')),(7,words[180])]:
                assert sum((a^b).bit_count() for a,b in zip(w,truth,strict=True))==n
                print('errors',n,'stock',w in stock_set,'stable',w in stable,
                      'support',[c for c,x in donors.items() if x==w])


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    with TemporaryDirectory() as tmp:
        run(Path(sys.argv[1]).resolve(),Path(tmp),*map(Path,sys.argv[2:]))
