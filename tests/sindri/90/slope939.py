"""Test a common affine timing fit on frozen prefix pairs. No delivery."""
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

import numpy as np

from clock938 import impair, pairs
from full933 import cost

WIDTH = 4800
CASES = [(lag, ppm) for ppm in (0, -10, 10) for lag in (-8, 8)]
EXTRA = [(5.25, -17.5), (-3.75, 17.5)]


def anchors(xs):
    # Select on template similarity and energy only, independent of input lag.
    starts = []
    for start in range(WIDTH, len(xs[0])-WIDTH, WIDTH):
        a, b = (x[start:start+WIDTH] for x in xs)
        if min(a@a, b@b) > WIDTH*1000**2 and a@b > .99999*np.sqrt((a@a)*(b@b)):
            starts.append(start)
    assert len(starts) >= 2
    return [(s, (xs[0][s:s+WIDTH]+xs[1][s:s+WIDTH])*.5)
            for s in (starts[0], starts[-1])]


def peak(y, start, x):
    corr = []
    energy = x@x
    for lag in range(-32, 33):
        w = y[start+lag:start+lag+WIDTH]
        corr.append((x@w)/np.sqrt(energy*(w@w)))
    k = int(np.argmax(corr))
    assert 0 < k < 64 and corr.count(corr[k]) == 1 and corr[k] > 0
    a, b, c = corr[k-1:k+2]
    return k-32 + .5*(a-c)/(a-2*b+c)


def estimate(y, windows):
    (s, a), (t, b) = windows
    left = peak(y, s, a)
    slope = (peak(y, t, b)-left)/(t-s)
    return left - slope*(s+(WIDTH-1)/2), slope*1e6


def score(y, xs, lag, ppm):
    z = y[32:-32]
    costs = [cost(z, impair(x, lag, ppm)[32:-32], len(z)) for x in xs]
    return costs[1]-costs[0]


def run(records):
    for label, kind, y, xs, ref in records:
        windows = anchors(xs)
        for delay, ppm in CASES+EXTRA:
            z = impair(y, delay, ppm)
            lag, rate = estimate(z, windows)
            diff = score(z, xs, lag, rate)
            err = max(abs(lag-delay + (rate-ppm)*1e-6*t) for t in (0, len(y)-1))
            print(label, kind, delay, ppm, windows[0][0], windows[1][0],
                  round(err, 6), round(diff*(1-2*ref)), flush=True)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    with TemporaryDirectory() as tmp:
        run(pairs(Path(sys.argv[1]).resolve(), Path(tmp), list(map(Path, sys.argv[2:]))))
