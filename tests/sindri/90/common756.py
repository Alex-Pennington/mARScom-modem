"""Shared, candidate-invariant calibration with nested ranking windows."""
from pathlib import Path
import sys

import numpy as np

from window755 import cases


def calibrate(obs,loc,waves):
    # Exclude a time if any allowed lag would use differing candidate PCM.
    offsets = np.arange(-24,25)
    flank = loc+np.r_[-2160:-1201,1202:2161]
    indices = flank[None,:]+offsets[:,None]
    invariant = (waves==waves[0]).all(axis=0)
    flank = flank[invariant[indices].all(axis=0)]
    x = waves[0,flank[None,:]+offsets[:,None]]
    y = obs[flank]
    energy = np.sum(x*x,axis=1)
    if not np.all(energy>0):
        return None
    levels = (x@y)/energy
    losses = np.sum((x*levels[:,None]-y)**2,axis=1)
    losses[levels<=0] = np.inf
    first,second = np.argsort(losses)[:2]
    if not losses[first]<losses[second]:
        return None
    return int(offsets[first]),float(levels[first]),len(flank)


def compare(obs,loc,waves,cal):
    if cal is None:
        return None,None
    lag,level,count = cal
    index = np.arange(24,len(obs)-24)
    t = index-loc
    inner = abs(t)<=1201
    model = level*waves[:,index+lag]
    outside = np.sum((obs[index[~inner]]-model[:,~inner])**2,axis=1)/(900**2+4**2+1/12)
    costs = []
    for shift in (-1,0,1):
        g = np.sin(np.pi*np.minimum(abs(t[inner]-shift),1200)/2400)
        r = obs[index[inner]]-g*model[:,inner]
        costs.append(np.sum(r*r/((900*g)**2+4**2+1/12),axis=1))
    local = np.min(costs,axis=0)

    def pick(score):
        best = np.flatnonzero(score==score.min())
        return int(best[0]) if len(best)==1 else None

    return pick(local),pick(local+outside)


def evaluate(rows, calibration=calibrate, scoring=compare):
    groups = {'inner':[], 'full':[]}
    counts = []
    for key,loc,obs,waves,truth,flags,old in rows:
        cal = calibration(obs,loc,waves)
        if cal is not None:
            counts.append(cal[2])
        choices = scoring(obs,loc,waves,cal)
        reverse = scoring(obs,loc,waves[::-1],calibration(obs,loc,waves[::-1]))
        assert choices==tuple(None if i is None else len(waves)-1-i for i in reverse)
        before = old is not None and truth[old]
        for label,new in zip(groups,choices,strict=True):
            after = new is not None and truth[new]
            f = [] if new is None else flags[new][flags[new]>=0]
            groups[label].append([truth.any(),after,after and not before,
                                  before and not after,new is None,after and all(f),
                                  not after and any(f),not truth.any() and new is not None])
        if not before or choices[1]!=old:
            print(*key,np.flatnonzero(truth).tolist(),old,*choices,cal)
    print('fit',len(counts),min(counts,default=0),max(counts,default=0))
    for label,data in groups.items():
        print(label,len(data),*map(sum,zip(*data)))


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    evaluate(cases(*(Path(s) for s in sys.argv[1:])))
