"""Test multipath-sensitive waveform scoring on saved single-bit alternatives."""
from pathlib import Path
import sys

import numpy as np
import stress766


def score(obs,templates):
    # Exclude every observation whose predictor could touch a changed sample.
    x = np.lib.stride_tricks.sliding_window_view(templates,49,axis=1)
    unaffected = (x[0]==x[1]).all(axis=1)
    assert unaffected.any() and not unaffected.all()
    y = obs[24:-24]
    h,_,rank,_ = np.linalg.lstsq(x[0,unaffected],y[unaffected],rcond=None)
    assert rank==49 and np.isfinite(h).all()
    costs = [np.sum((y[~unaffected]-v[~unaffected]@h)**2) for v in x]
    return float(costs[0]-costs[1])


def run(cache,log):
    stress766.check(log)
    groups = {}
    pending = set(cache.glob('*.npz'))
    for row in log.read_text().splitlines():
        _,seed,arm,j,lag,delta,c,b,a,g,r = row.split()
        path = cache/f'{seed}-{arm}.npz'
        pending.remove(path)
        with np.load(path,allow_pickle=False) as f:
            obs = f['observed'].astype(float)
            waves = f['templates']
        assert waves.shape==(2,len(obs)) and int(j)>=1536
        idx = np.flatnonzero(waves[0]!=waves[1])
        assert len(idx)>0 and int(lag)==0
        safe = np.lib.stride_tricks.sliding_window_view(waves[0]==waves[1],49).all(axis=1)
        t = np.flatnonzero(safe)+24
        x = waves[0,t]
        level = (x@obs[t])/(x@x)
        costs = [np.sum((obs[idx]-level*v[idx])**2) for v in waves]
        assert np.isclose(costs[0]-costs[1],float(delta),rtol=1e-10,atol=.001)
        change = score(obs,waves)
        assert change==-score(obs,waves[::-1])
        previous = float(delta)>0
        choose = change>0
        if choose==previous:
            errors = int(a)
        elif not choose:
            errors = int(b)
        else:
            # No truth positions in the saved cache. Do not guess the sign
            # of a previously unscored flip when stock was already wrong.
            errors = 1 if int(b)==0 else None
        print('case',seed,arm,j,b,a,errors,change)
        groups.setdefault(seed[:3],[]).append([int(b)==0,int(a)==0,errors==0,
            errors is None,int(b)>0 and errors==0,int(b)==0 and errors==1,
            int(a)==0 and errors!=0])
    assert not pending
    for label,data in groups.items():
        print('taps',label,len(data),*map(sum,zip(*data)))


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    run(*(Path(s) for s in sys.argv[1:]))
