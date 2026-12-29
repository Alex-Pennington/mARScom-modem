"""Power-only negative control. No decoding, repair or changed decisions."""
from pathlib import Path
import random
import sys
from tempfile import TemporaryDirectory

import numpy as np

from blocks771 import observe, render


def ratio(y):
    # Skip 250 ms at both ends, as in the 772 channel generator.
    active = y[12000:-12000]
    x = np.lib.stride_tricks.sliding_window_view(active,480)[::120]
    powers = np.mean(x*x,axis=1)
    middle = np.median(powers)
    assert middle>0 and np.isfinite(powers).all()
    return float(min(powers)/middle)


def run(tx):
    with TemporaryDirectory() as tmp:
        for group in (772,773):
            rows = []
            for seed in range(group*10000+101,group*10000+105):
                data = random.Random(seed).randbytes(240)
                x = render(tx,Path(tmp),data)
                assert len(x)==41545
                values = []
                for arm in ('aligned','advance','delay','echo'):
                    y = observe(x,arm,seed)
                    values.append(ratio(y))
                    if arm=='aligned':
                        dip = y.copy()
                        dip[18316:20716] = np.rint(y[18316:20716]*np.abs(
                            np.cos(np.pi*np.arange(2400)/2400)))
                rows.append(values+[ratio(dip)])
            for name,v in zip(('aligned','advance','delay','echo','dip'),np.array(rows).T):
                print(group,name,len(v),int(sum(v<.25)),min(v),max(v))


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    run(Path(sys.argv[1]).resolve())
