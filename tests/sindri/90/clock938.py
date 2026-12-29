"""Estimate a shared integer lag from an early, payload-independent interval."""
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

import numpy as np

from shift937 import compare, pairs, render


def impair(y, delay, ppm):
    # Positive ppm adds delay as the recording progresses.
    t = np.arange(len(y), dtype=float)
    return np.interp((t-delay)/(1+ppm*1e-6), t, y, left=0., right=0.)


def estimate(y, preamble, start=24000):
    x = preamble
    lags = range(-16, 17)
    dots = []
    for lag in lags:
        z = y[start+lag:start+lag+len(x)]
        dots.append((z@x)/np.sqrt((x@x)*(z@z)))
    k = int(np.argmax(dots))
    assert dots[k] > 0 and dots.count(dots[k]) == 1
    return lags[k]


def reference(root, d):
    # TX normalizes the entire clip. Use one fixed reference for every list.
    pcm = render(root, d, bytes(240), ())
    return np.frombuffer(pcm, dtype='<i2')[24000:33600].astype(float)


def run(records, preamble):
    for label, kind, y, xs, ref in records:
        for x in xs:
            w = x[24000:33600]
            assert w@preamble / np.sqrt((w@w)*(preamble@preamble)) > .99999
        dots = [y[8:-8] @ x[8-lag:len(y)-8-lag] for x in xs for lag in (-8, 8)]
        assert max(dots) < 0
        for ppm in (0, -10, 10):
            for delay in (-8, 8):
                z = impair(y, delay, ppm)
                lag = estimate(z, preamble)
                margin = compare(z, xs, lag, crop=32)*(1-2*ref)
                print(label, kind, ppm, delay, lag, round(margin), flush=True)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    with TemporaryDirectory() as tmp:
        root = Path(sys.argv[1]).resolve()
        run(pairs(root, Path(tmp), list(map(Path, sys.argv[2:]))), reference(root, Path(tmp)))
