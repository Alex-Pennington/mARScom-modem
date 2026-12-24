# SPDX-License-Identifier: GPL-3.0-or-later
"""Archived sensitivity diagnostic only. Freeze an integer union before scoring."""
from copy import copy
from pathlib import Path
from time import process_time
from unittest.mock import patch
import joint532
from delay535 import np, estimate, read, BANDS, CubicSpline, pulse, CASES
from template533 import chips
from spacing534 import (block, shape, map529, project, quadratic, guarded,
                        ROOT, word, unpack, EPS)
import json

# Signed samples at 9600 Hz, inclusive. Last two are diagnostics behind vetoes.
PAIRS = [(10,11),(-19,-18),(9,10),(-11,-10),(9,10),(-11,-10),(9,10)]
CACHE = Path('rank535')


def translate(z, band, freq, d):
    w = copy(z)
    w.lag = d
    w.bank = np.zeros_like(z.bank)
    response,peak = pulse(band,freq)
    for i,row in enumerate(chips()):
        for j,symbols in enumerate(row):
            tx = np.zeros(125,complex)
            tx[::4] = symbols
            v = np.convolve(tx,response)
            f = CubicSpline(np.arange(len(v)),v,extrapolate=False)
            for a in (0,1):
                k = 2*(z.start+np.arange(z.y.shape[1]))-128*i+peak-a*d
                keep = (k>=0)&(k<=len(v)-1)
                w.bank[i,j,a,keep] = f(k[keep])
    assert np.isfinite(w.bank).all()
    return w


def freeze(seed,i,r,band,pair):
    if r.delay:
        z = map529.grid(seed,'stock',i)
    else:
        prefix = joint532.bank/str(seed)/'lag-10'
        assert prefix.with_suffix('.ok').read_text()==(ROOT/str(seed)/'ready').read_text()
        with patch.object(map529,'root',joint532.bank):
            z = map529.grid(seed,prefix.name,i)
    pools = [np.array(block(seed,i)[1])]
    for d in pair:
        model = translate(z,band,r.frequency,d)
        np.testing.assert_allclose(model.bank,shape(z,band,r.frequency,d).bank,rtol=0,atol=1e-12)
        for grid in (model,shape(z,None,0,d)):
            pools.extend(project(grid,j)[0] for j in range(3))
    return z,np.unique(np.concatenate(pools))


def score(z,words):
    wider = copy(z)
    wider.guard += 1
    return np.hstack((quadratic(z,words),guarded(z,words),guarded(wider,words)))


def run(seed,pair):
    path = ROOT/str(seed)
    stock = json.loads((path/'receiver').read_text())[4][0]
    r = read(seed)
    fits = estimate(r)
    if stock[2]:
        print(seed,'protected delivery',stock[3], 'positive folds',sum(t[3]>0 for t in fits[:4]),flush=True)
        return
    b,integer,d,_,_ = fits[-1]
    assert all(t[0]==b for t in fits)
    ds = sorted({np.clip(t[2],*pair) for t in fits} | {float(integer)})
    assert pair[0]<=d<=pair[1]
    for i in ([5,6] if seed==5320602 else [stock[4]]):
        z,words = freeze(seed,i,r,BANDS[b],pair)
        print(seed,i,len(words),'guard',z.guard,'full delay',d,'test',ds,flush=True)
        for lag in sorted(ds,key=lambda l:abs(l-d)):
            file = CACHE/f'{seed}_{i}_{lag:.2f}.npz'
            if file.exists():
                data = np.load(file)
                np.testing.assert_array_equal(words,data['words'])
                v = data['scores']
            else:
                start = process_time()
                v = score(translate(z,BANDS[b],r.frequency,lag),words)
                seconds = process_time()-start
                np.savez(file,words=words,scores=v,seconds=seconds)
            chosen = words[v.argmax(0)]
            ref = unpack((path/'reference').read_text())
            truth = word(ref[40*i:40*(i+1)])
            if truth not in words:
                print(seed,i,lag,'absent',len(set(chosen)),flush=True)
                continue
            t = v[words==truth][0]
            gap = t-v[words!=truth].max(0)
            print(seed,i,lag,'ranks',1+(v>t+EPS).sum(0),'advantage',np.round(gap*1000,3),
                  'errors',[int(w^truth).bit_count() for w in chosen],flush=True)


if __name__=='__main__':
    CACHE.mkdir(mode=0o700,exist_ok=True)
    for s,pair in zip(CASES,PAIRS+[None,None],strict=True):
        run(s,pair)
