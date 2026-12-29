"""Oracle neighborhood factorial with one frozen timing fit per received signal."""
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

import numpy as np

from local981 import cost, estimate, impair, packed, render
from neighbor982 import fixtures, patch

SIDES = ((0,0), (6,0), (0,6), (6,6))


def wave(root, d, word, sites=()):
    return np.frombuffer(render(root, d, packed(word), sites), dtype='<i2').astype(float)


def fit(y, x):
    return estimate(y, [(s,x[s:s+4800]) for s in (24000,744000)])


def costs(root, d, y, word, j, timing):
    result = []
    for sites in ((),(j+1,),(j,),(j,j+1)):
        template = impair(wave(root, d, word, sites), *timing)
        result.append(cost(y[32:-32],template[32:-32],len(y)))
    return result


def run(root, d, dirs):
    timing = {}
    count = 0
    for key, y, delay, ppm, truth, early, j in fixtures(root,d,dirs):
        if key not in timing:
            timing[key] = fit(y,wave(root,d,early))
            lag,rate = timing[key]
            err = max(abs(lag-delay+(rate-ppm)*t*1e-6) for t in (0,len(y)-1))
            print(key,'error',round(err,6))
        out = {}
        for left,right in SIDES:
            word = tuple(patch(early,truth,j,left,right))
            if word not in out:
                c = costs(root,d,y,word,j,timing[key])
                out[word] = [round(x-min(c)) for x in c]
                assert out[word].count(0) == 1
        ref = 2*(early[j]^truth[j])+(early[j+1]^truth[j+1])
        for left,right in SIDES:
            word = tuple(patch(early,truth,j,left,right))
            print(key,j,ref,left,right,*out[word],flush=True)
        count += 1
    assert count == 11


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    with TemporaryDirectory() as tmp:
        run(Path(sys.argv[1]).resolve(), Path(tmp), list(map(Path,sys.argv[2:])))
