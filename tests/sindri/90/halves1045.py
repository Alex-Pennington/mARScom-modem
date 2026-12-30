# SPDX-License-Identifier: GPL-3.0-or-later
"""Contrast observed rolling words on two disjoint PCM intervals without fitting."""
from itertools import combinations
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

import numpy as np

from quarter957 import (PINS, BAD, Random, SimpleNamespace, errors, sha256, read,
                        render, shifts, observe, packed)


HELD = {
    9680101: ('5f7ee5f548762ab9','4a586aad5f2415e0','b9d5ff01d4f15b3e'),
    9680102: ('c9588523ce4f45cb','2202c40e34b2bd8a','61ba3e9361e5c9f8')
}


def interval(raw):
    x = np.frombuffer(raw,dtype='<i2')
    assert x.size==792240
    return x[254400:283200].astype(float)


def contrast(y,a,b):
    # Split after the first sample reaching half of the difference energy.
    energy = np.cumsum((a-b)**2)
    if not energy[-1]:
        return None
    stop = int(np.searchsorted(energy,energy[-1]/2))+1
    if energy[stop-1]==energy[-1]:
        return None

    def cosine(u,v):
        scale = np.linalg.norm(u)*np.linalg.norm(v)
        if not scale:
            raise ValueError('no signal')
        return np.dot(u,v)/scale

    return tuple(cosine(y[k],a[k])-cosine(y[k],b[k])
                 for k in (slice(stop),slice(stop,None)))


def contest(y,templates):
    wins = [0]*len(templates)
    votes = []
    for i,j in combinations(range(len(templates)),2):
        delta = contrast(y,templates[i],templates[j])
        votes.append(delta)
        if delta is None:
            continue
        if min(delta)>0:
            wins[i]+=1
        if max(delta)<0:
            wins[j]+=1
    needed = len(templates)-1
    return (wins.index(needed) if needed and needed in wins else None), votes


def run(root,d,cache,held,expand=None,extract=interval,inspect=None):
    assert sha256((root/'core.py').read_bytes()).hexdigest()==(
        '2354324ab8ecaeb9c663031332b39dc9a46ced3e185b98884c632ff48e6e4871')
    sys.path.insert(0,str(root))
    import core
    for seed,pins in {**PINS,**HELD}.items():
        truth = Random(seed).randbytes(240)
        args = SimpleNamespace(seed=seed,sigma=30000,truth=truth)
        raw = dict(core.signals(render(root,d,truth,()),args))['noise']
        rolling = []
        extra = []
        for i in range(3):
            ref,v = read(cache if seed in BAD else held,f'{seed}-{i}')
            assert packed(ref)==truth
            word = packed(observe(v,1920)[0])
            if seed in BAD:
                assert sorted(errors(truth,word))==sorted(BAD[seed][i])
            else:
                assert len(errors(truth,word))==((29,30,8) if seed==9680101 else (0,0,0))[i]
            rolling.append(word)
            if expand:
                extra.extend(expand(seed,i,v))
        words = list(dict.fromkeys(rolling+extra))
        waves = [extract(render(root,d,w,())) for w in words]
        if inspect:
            inspect(seed,words,waves)
        print(seed,'errors',[len(errors(truth,w)) for w in words],flush=True)
        for i,(_,pcm,clips) in enumerate([(0,raw,0),*shifts(raw,(.25,-.25))]):
            assert not clips and core.sha(pcm)[:16]==pins[i]
            winner,votes = contest(extract(pcm),waves)
            print(seed,i,winner,[None if v is None else tuple(round(float(e)*1e6,2)
                  for e in v) for v in votes],flush=True)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    with TemporaryDirectory() as d:
        run(Path(sys.argv[1]).resolve(),Path(d),*map(Path,sys.argv[2:]))
