"""Hold the received fade, wrong stock context and challenged bit fixed."""
from pathlib import Path
from random import Random
import sys

import numpy as np

from context879 import flip
from floor758 import errors
from noise774 import local, fade
from taps767 import score


def probe(a,ns,seed,bit,floor,post):
    a.seed = seed
    a.truth = Random(seed).randbytes(240)
    x = ns['render'](a.truth)
    clear = ns['channel'](x,'aligned')
    dip = fade(clear,floor) if post else ns['channel'](fade(x,floor),'aligned')
    intact,_,ok,_ = ns['observe'](clear,1920)
    assert ok and intact == a.truth
    raw,soft,clean,variant = ns['observe'](dip,1920)
    old = errors(raw,a.truth)
    result = ns['compare'](dip,raw,soft,clean,variant)
    assert clean and old and bit not in old and result['test']==bit
    assert result['selected'] != result['whole']
    qr = sum(u-v for u,v,_,_ in result['segments'])
    stock = [ns['render'](p) for p in (raw,flip(raw,bit))]
    modeled = [fade(w,floor) for w in stock]
    obs = np.asarray([dip,clear],dtype=float)
    matrices = [np.asarray(pair,dtype=float) for pair in (stock,modeled)]
    same = np.logical_and.reduce([w[0] == w[1] for w in matrices])
    train = np.lib.stride_tricks.sliding_window_view(same,49).all(axis=1)
    y = obs[:,24:-24].T
    print(seed, bit, 'other errors', len(old), 'scored', int((~train).sum()))
    for name,w in zip(('flat','known'),matrices):
        pair = score(obs[0],w)
        if name == 'flat':
            assert np.isclose(pair,qr,atol=.01,rtol=1e-8)
        windows = np.lib.stride_tricks.sliding_window_view(w,49,axis=1)
        h,_,rank,_ = np.linalg.lstsq(windows[0,train],y[train],rcond=None)
        assert rank == 49 and np.isfinite(h).all()
        loss = [np.sum((y[~train]-v[~train]@h)**2,axis=0) for v in windows]
        print(name, 'pair',round(pair,2),'fixed dip / intact',(loss[0]-loss[1]).round(2).tolist())


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    with local(Path(sys.argv[1]).resolve()) as (a,ns):
        for args in [(7740103,581,.50,False),(7740102,611,.25,False),
                     (7740104,727,.25,False),(7720102,455,0.,True)]:
            probe(a,ns,*args)
