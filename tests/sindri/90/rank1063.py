# SPDX-License-Identifier: GPL-3.0-or-later
"""Rank expanded stock plus direct projections, then remove the true word."""
from project1062 import (Path,sys,TemporaryDirectory,capture,packed,observe,three,
                         sha256,rolling,metrics,unpacked,project)
from paths1060 import paths,render,choose


def run(root,d,old,more,fresh,folder):
    assert sha256((root/'core.py').read_bytes()).hexdigest()==(
        '2354324ab8ecaeb9c663031332b39dc9a46ced3e185b98884c632ff48e6e4871')
    sys.path[:0] = [str(root),str(root/'third_party/m110-modem/test/harris')]
    import core
    for seed in (10030101,10500102,10030102,10500101):
        traces,pcm,truth = capture(root,d,old,more,fresh,seed)
        groups = [three(t[:3840]) for t in traces]
        assert not any(t for _,t in groups)
        stock_paths = [observe(t,1920)[0] for t in traces]+[unpacked(w) for g,_ in groups for w in g]
        src = (old,folder,f'{seed}-noise','') if seed<10500000 else (fresh,fresh,f'{seed}-0','.cache')
        stock,half = metrics(*src,return_rows=True)
        assert packed(rolling(stock))==packed(stock_paths[0]) and packed(rolling(half))==truth
        count,values = paths(stock_paths)
        assert count=={10030101:190,10500102:10,10030102:126,10500101:7}[seed]
        words = [x.to_bytes(240,'little') for x in values]
        words.extend(packed(w) for w in project(stock,half,2))
        words = list(dict.fromkeys(words))
        waves = [render(root,d,w,()) for w in words]
        for omit in (False,True):
            if omit:
                i = words.index(truth)
                del words[i],waves[i]
                assert truth not in words
            indices = [choose(y,waves) for y in pcm]
            errors = [None if i is None else sum((a^b).bit_count()
                      for a,b in zip(words[i],truth)) for i in indices]
            print(seed,len(words),'omit',omit,'indices',indices,'errors',errors,flush=True)
        del waves


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    with TemporaryDirectory() as tmp:
        run(Path(sys.argv[1]).resolve(),Path(tmp),*map(Path,sys.argv[2:]))
