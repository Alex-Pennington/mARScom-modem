"""Check local template support and a delay oracle without regenerating lists."""
import array
import itertools
from pathlib import Path
import sys

import numpy as np

import flank753
import fraction754 as sim

# The original estimators normally run in the isolated native task namespace.
flank753.np = sim.np = np
sim.array = array
sim.clamp = lambda v: max(-32767,min(32767,round(v)))


def cases(cache, log):
    sim.check(log)
    files = set(cache.glob('*.npz'))
    for line in log.read_text().splitlines():
        if not line.startswith('test '):
            continue
        _,seed,arm,d,*v = line.split()
        if arm in ('full','low'):
            continue
        path = cache/f'{seed}-{arm}-{d}.npz'
        files.remove(path)
        with np.load(path,allow_pickle=False) as f:
            loc, obs = int(f['loc']),f['observed'].astype(float)
            waves, truth, flags = f['templates'],f['correct'],f['flags']
        n = len(waves)
        assert waves.shape==(n,len(obs)) and flags.shape==(n,3)
        assert truth.shape==(n,) and truth.sum()==int(v[4]) and n==int(v[3])
        assert np.all((flags>=0).sum(axis=0)==1) and np.all((flags>=0).any(axis=1))
        winner,lag,level = flank753.rank(obs,loc,dict(enumerate(waves)))
        assert str(lag)==v[-2] and str(level)==v[-1]
        assert int(winner is not None and truth[winner])==int(v[5])
        assert int(winner is None)==int(v[6])
        if winner is not None:
            assert (int(sum(flags[winner]==1)),int(sum(flags[winner]>=0)))==tuple(map(int,v[7:9]))
        yield (seed,arm,float(d)),loc,obs,waves,truth,flags,winner
    assert not files


def support(waves,loc):
    # Number of pairwise comparisons distinguishing each region.
    distance = np.abs(np.arange(waves.shape[1])-loc)
    out = []
    for a,b in itertools.combinations(waves,2):
        delta = distance[a!=b]
        assert len(delta)
        out.append((bool((delta<=1201).any()),bool(((delta>=1202)&(delta<=2160)).any()),
                    bool((delta>2160).any())))
    return out


def oracle(waves,d):
    if not d:
        return waves
    # Apply only the known fractional shift. Level remains fitted.
    t = np.arange(-32,33)
    taps = np.sinc(t-d)*np.kaiser(65,8.6)
    taps /= taps.sum()
    return np.array([np.convolve(x,taps,'same') for x in waves])


def run(cache,log):
    results = []
    for key,loc,obs,waves,truth,flags,old in cases(cache,log):
        comparable = support(waves,loc)
        aligned = oracle(waves,key[2])
        new,lag,_ = flank753.rank(obs,loc,dict(enumerate(aligned)))
        if not key[2]:
            assert old==new
        before = old is not None and truth[old]
        after = new is not None and truth[new]
        results.append([truth.any(),before,after,after and not before,before and not after,
                        new is None,after and min(flags[new][flags[new]>=0])==1,
                        not after and new is not None and (flags[new]==1).any(),
                        any(not a for a,b,c in comparable),any(not (a or b) for a,b,c in comparable)])
        if not (before and after):
            print(*key,'truth',np.flatnonzero(truth).tolist(),'winners',old,new,
                  'support', [''.join(str(int(b)) for b in x) for x in comparable])
    assert len(results)==24
    print('all',*map(sum,zip(*results)))


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    run(*(Path(s) for s in sys.argv[1:]))
