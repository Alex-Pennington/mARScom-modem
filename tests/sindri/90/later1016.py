"""Locate support for the remaining noisy right-only rival. No new demodulations."""
from collections import Counter
from pathlib import Path
import sys

from closed1013 import closest, closed, encode, records


def run(cache):
    data = {}
    for key, truth, v, _ in records(cache):
        rel = v[:3840]*[2*(1-2*b) for b in encode(truth)]
        data[key] = rel
    key = '10030102-noise'
    rel = data[key]
    cost, bits = closest(rel[:, None], 678, 720, [1])
    assert cost == -12 and closed(rel[1356:1440].tolist()).total() == 2
    mask = list(encode([int(i in bits) for i in range(1920)]))
    indices = [i for i, b in enumerate(mask) if b]
    assert min(indices) >= 1356 and max(indices) < 1440
    print('bits', bits, 'coded positions', indices)
    for name, x in data.items():
        terms = x[indices]
        assert int(terms.sum()) == int(x @ mask)
        checks = []
        for index in indices:
            window = x[1356:1440].copy()
            window[index-1356] = 0
            counts = closed(window.tolist())
            checks.append((counts.total()-counts[0], counts[0]))
        print(name, 'counts of strict/tied pairs', Counter(checks),
              'rivals at', [i for i, (n, _) in zip(indices, checks) if n])
        print(name, 'cost', int(terms.sum()), 'terms', terms.tolist())
    assert int(rel[indices].sum()) == cost
    # Change one observation at a time. An erasure may expose another path.
    for i in indices:
        copy = rel[1356:1440].copy()
        copy[i-1356] = 0
        h = closed(copy.tolist())
        print(i, 'erased rival', cost-int(rel[i]), 'strict/tied incl truth',
              h.total()-h[0], h[0], 'best', min(h))


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    run(Path(sys.argv[1]))
