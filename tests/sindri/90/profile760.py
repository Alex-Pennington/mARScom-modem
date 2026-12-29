"""Fit a positive cosine minimum and its integer location without reference bytes."""
from pathlib import Path
import sys

import numpy as np

from floor758 import LABELS, SEEDS


def valley(energy):
    if len(energy)<2880:
        return None
    integral = np.r_[0.,np.cumsum(energy)]
    peak = np.max(integral[720:]-integral[:-720])
    if peak<=0:
        return None
    k = np.arange(1440,len(energy)-1440+1)
    side = np.minimum(integral[k-480]-integral[k-1200],integral[k+1200]-integral[k+480])
    eligible = np.flatnonzero(side>=peak/20)
    if not len(eligible):
        return None
    middle = integral[k+32]-integral[k-32]
    ratio = (720/64)*middle[eligible]/side[eligible]
    i = ratio.argmin()
    return int(k[eligible[i]]) if ratio[i]<.24 else None


def estimate(obs):
    energy = np.square(np.asarray(obs,dtype=float))
    coarse = valley(energy)
    if coarse is None:
        return None
    y = energy[coarse-1440:coarse+1440]
    windows = np.lib.stride_tricks.sliding_window_view(y,2400)
    minima = np.arange(161)/400
    shape = np.sin(np.pi*np.abs(np.arange(-1200,1200))/2400)
    g = shape+(1-shape)*minima[:,None]
    # Four counts at nominal RMS 8000 keep variance positive at a null.
    var = (g*g+.0005**2)/(1+.0005**2)
    scaled = y.sum()+(1/var-1)@np.ascontiguousarray(windows.T)
    if np.min(scaled)<=0:
        return None
    costs = len(y)*np.log(scaled/len(y))+np.log(var).sum(axis=1)[:,None]
    i,j = np.unravel_index(costs.argmin(),costs.shape)
    # Check that the moving correction matches the full-window objective.
    envelope = np.ones_like(y)
    envelope[j:j+2400] = var[i]
    direct = len(y)*np.log(np.mean(y/envelope))+np.log(envelope).sum()
    assert abs(direct-costs[i,j])<1e-6
    return int(coarse+j-240),float(minima[i])


def audit(cache):
    assert estimate(np.zeros(4000)) is None and estimate(np.ones(4000)) is None
    for arm in LABELS:
        for s in SEEDS:
            with np.load(cache/f'{s}-{arm}.npz',allow_pickle=False) as f:
                result = estimate(f['observed'])
            if result is None:
                print(s,arm,'none')
            else:
                print(s,arm,result[0]-19516,result[1])


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    audit(Path(sys.argv[1]))
