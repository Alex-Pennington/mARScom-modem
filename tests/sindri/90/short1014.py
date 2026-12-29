"""Smallest within-block closed window excluding truth from a list of 32."""
from collections import Counter
from itertools import product
from pathlib import Path
import sys

from closed1013 import check, closed, closest, encode, records


def scan(rel, width):
    for lo in range(630, 721-width):
        end = lo+width
        h = closed(rel[2*lo:2*end].tolist())
        yield lo, end, h.total()-h[0], h[0], min(h)


def shortest(rel):
    # Extending a window with true exterior bits preserves every closed rival.
    low, high = 6, 90
    assert next(scan(rel, high))[2] >= 32
    while high-low > 1:
        mid = (low+high)//2
        if any(x[2] >= 32 for x in scan(rel, mid)):
            high = mid
        else:
            low = mid
    short = max(scan(rel, low), key=lambda x: x[2])
    assert short[2] < 32
    winners = [x for x in scan(rel, high) if x[2] >= 32]
    assert winners
    print('width', high, 'previous maximum', short, 'all shortest', winners)
    # Independent enumeration of all free bits in the unique minimum.
    assert len(winners) == 1 and high == 21
    lo, end, _, _, _ = winners[0]
    values = rel[2*lo:2*end].tolist()
    counts = Counter()
    masks = []
    for bits in product((0, 1), repeat=high-6):
        cost = sum(c*x for c, x in zip(encode(bits+(0,)*6), values, strict=True))
        if cost <= 0:
            counts[cost] += 1
        if cost < 0:
            masks.append(bits)
    assert counts == closed(values)
    print('strict rivals excluded per correct bit', lo, list(map(sum, zip(*masks))))
    for width in (1, 3, 15):
        restricted = closed(values, range(width))
        assert restricted.total()-restricted[0] == sum(not any(b[:width]) for b in masks)
    return high


def run(cache):
    check()
    data = {}
    for key, truth, v, _ in records(cache):
        rel = v[:3840].copy()
        rel *= [2*(1-2*b) for b in encode(truth)]
        data[key] = rel
    width = shortest(data['10030101-noise'])
    for key, rel in data.items():
        for stop in (658, 660, 672, 678):
            fixed = range(657-630, stop-630)
            h = closed(rel[2*630:2*720].tolist(), fixed)
            print(key, 'fixed [657,', stop, ') strict, inclusive, best', h.total()-h[0],
                  h.total(), min(h))
        windows = list(scan(rel, width))
        assert len(windows) == 91-width
        for lo, end, _, _, minimum in windows:
            best, _ = closest(rel[:, None], lo, end, [1])
            assert min(best, 0) == minimum
        print(key, 'maximum strict', max(x[2] for x in windows),
              'maximum inclusive', max(x[2]+x[3] for x in windows),
              'qualifying', sum(x[2] >= 32 for x in windows))


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    run(Path(sys.argv[1]))
