"""Known-envelope diagnostic only. Each tested payload bit is correct at baseline."""
from pathlib import Path
from random import Random
import sys

import numpy as np

from context879 import flip
from noise774 import local, fade
from taps767 import score


def test(a,ns,seed,bit,floor):
    a.seed = seed
    truth = Random(seed).randbytes(240)
    source = [ns['render'](p) for p in (truth,flip(truth,bit))]
    dipped = [fade(x,floor) for x in source]
    targets = [source[0], ns['channel'](source[0],'aligned'),
               dipped[0], ns['channel'](dipped[0],'aligned')]
    # Use one common mask even when integer rounding changes the pairwise mask.
    unscaled, scaled = [np.asarray(pair,dtype=float) for pair in (source,dipped)]
    common = np.all(unscaled == unscaled[0],axis=0) & np.all(scaled == scaled[0],axis=0)
    train = np.lib.stride_tricks.sliding_window_view(common,49).all(axis=1)
    y = np.asarray(targets,dtype=float)[:,24:-24].T
    assert train.any() and not train.all()
    for model,w in [('flat',unscaled), ('known',scaled)]:
        x = np.lib.stride_tricks.sliding_window_view(w,49,axis=1)
        h,_,rank,_ = np.linalg.lstsq(x[0,train],y[train],rcond=None)
        assert rank==49 and np.isfinite(h).all()
        losses = [np.sum((y[~train]-r[~train]@h)**2,axis=0) for r in x]
        delta = losses[0]-losses[1]
        # Compare to the original pairwise scorer on the noisy dip.
        original = score(np.array(targets[-1],dtype=float),w)
        print(seed,bit,model,'scored',int((~train).sum()),'common',delta.round(2).tolist(),
              'pair',round(original,2),flush=True)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    with local(Path(sys.argv[1]).resolve()) as (a,ns):
        for row in [(7740103,581,.50),(7740102,611,.25),(7740104,727,.25),(8800101,581,.50)]:
            test(a,ns,*row)
