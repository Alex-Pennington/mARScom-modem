"""Known-depth, displaced-envelope diagnosis. No timing search or bit selection."""
from pathlib import Path
from random import Random
import sys

import numpy as np

from context879 import flip
from floor758 import errors
from noise774 import local, fade

OFFSETS = (-10,-5,0,5,10)


def measure(a, ns, seed, bit, floor, expected):
    a.seed = seed
    a.truth = Random(seed).randbytes(240)
    source = ns['render'](a.truth)
    clear = ns['channel'](source,'aligned')
    intact,_,ok,_ = ns['observe'](clear,1920)
    assert ok and intact == a.truth
    if expected:
        dip = (fade(clear,0.) if seed==7720102 else
               ns['channel'](fade(source,floor),'aligned'))
        raw,_,clean,_ = ns['observe'](dip,1920)
        wrong = errors(raw,a.truth)
        assert clean and len(wrong)==expected and bit not in wrong
        observations = [dip,clear]
    else:
        raw = intact
        observations = [clear]
    base = [ns['render'](p) for p in (raw,flip(raw,bit))]
    waves = np.array([[fade(x,floor,18316+48*ms) for x in base] for ms in OFFSETS],dtype=float)
    same = (waves[:,0] == waves[:,1]).all(axis=0)
    train = np.lib.stride_tricks.sliding_window_view(same,49).all(axis=1)
    y = np.asarray(observations,dtype=float)[:,24:-24].T
    scores = []
    for pair in waves:
        v = np.lib.stride_tricks.sliding_window_view(pair,49,axis=1)
        h,_,rank,_ = np.linalg.lstsq(v[0,train],y[train],rcond=None)
        assert rank == 49 and np.isfinite(h).all()
        loss = [np.sum((y[~train]-w[~train]@h)**2,axis=0) for w in v]
        scores.append((loss[0]-loss[1])/1e6)
    print(seed,bit,'windows',int((~train).sum()),'scores',np.array(scores).T.round(3).tolist())


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    with local(Path(sys.argv[1]).resolve()) as (a,ns):
        for row in [(7740103,581,.50,71),(7740102,611,.25,109),
                    (7740104,727,.25,103),(7720102,455,0.,142),(8820101,581,.50,0)]:
            measure(a,ns,*row)
