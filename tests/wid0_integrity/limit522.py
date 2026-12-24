# SPDX-License-Identifier: GPL-3.0-or-later
"""Test two bounded alternatives for held-out waveform evidence.
Precondition for expansion: keep the 5193006 repair and correct 5153008
at both timings with the same rule. Lists for 5203004 are oracle probes."""
import numpy as np
from scipy.stats import rankdata
from fold522 import cache,scores
from localize522 import families


def alternatives(G,B,penalty,power):
    folds = [scores(G,B,penalty,power,origin)[:,:,0] for origin in (0,5)]
    evidence = np.mean(folds,axis=0)
    centered = evidence-np.median(evidence,axis=0)
    # Fixed conventional Huber cutoff in units of pooled robust spread.
    clip = 1.345*np.median(abs(centered))/0.67448975
    assert clip>0
    limited = np.clip(centered,-clip,clip)
    # A second test bounds each interval by its percentile within the list.
    ordinal = rankdata(evidence,axis=0,method='average')/len(G)
    return np.array([x.sum(1) for x in (evidence,limited,ordinal)])


def audit(path):
    with np.load(path) as z:
        totals = alternatives(z['G'],z['B'][:,:,:,:1],z['penalty'],z['power'])
        j = int(z['truth'])
        ranks = 1+(totals>totals[:,j,None]).sum(1)
        errors = z['errors'][totals.argmax(1)]
        print(path.stem,ranks.tolist(),errors.tolist(),flush=True)


if __name__=='__main__':
    for name in families:
        for timing in ('mid','prev'):
            audit(cache/f'{name}-{timing}.npz')
