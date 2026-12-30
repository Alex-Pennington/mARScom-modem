# SPDX-License-Identifier: GPL-3.0-or-later
"""Test all coupled moves on the selected seven sites without duplicate renders."""
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from itertools import combinations
from neighbor1053 import anchors, contrast, render, full


def subsets(sites,width):
    for group in combinations(sites,width):
        yield group,tuple(j for j in sites if j not in group)


def run(root,d,fresh,cache,folder):
    pcm,sites,pair = anchors(root,d,fresh,cache,folder)
    seen = set()
    wins = {(k,j):[] for k in range(2) for j in range(2,6)}
    for width in (2,3):
        for subset,complement in subsets(sites,width):
            for k,group in enumerate((subset,complement)):
                assert group not in seen
                seen.add(group)
                alt = full(render(root,d,pair[0][0],group))
                for i,(_,wave) in enumerate(pair):
                    gaps = [contrast(y,alt,wave) for y in pcm]
                    assert all(g is not None for g in gaps)
                    margin = min(min(g) for g in gaps)
                    if margin>0:
                        flips = group if i==0 else (complement if k==0 else subset)
                        wins[i,len(flips)].append((float(margin),flips))
        assert len(seen)==(42 if width==2 else 112)
        for i in range(2):
            print('anchor',i,'distance',width,'wins',len(wins[i,width]),flush=True)
        if width==2 and wins[0,2] and not wins[1,2]:
            break
    for (i,width),choices in sorted(wins.items()):
        if len(seen)==42 and width in (3,4):
            continue
        print(i,width,len(choices),'best',max(choices,default=None),flush=True)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    with TemporaryDirectory() as tmp:
        run(Path(sys.argv[1]).resolve(),Path(tmp),*map(Path,sys.argv[2:]))
