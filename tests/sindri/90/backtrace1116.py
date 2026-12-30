# SPDX-License-Identifier: GPL-3.0-or-later
"""Measure release-time excess for each wrong minimum tied at 700."""
from survive1115 import Path, sys, inputs, forced, minima, path_cost


def excess(v, i, t):
    bit = 1-((t >> i) & 1)
    end = i+36
    ref = list(forced(v, i))
    low, words = minima(v[:1402], i, bit)
    assert low == ref[700-i][bit]
    result = []
    for word in words:
        release = path_cost(v, word, end)-ref[36][bit]
        later = min(path_cost(v, word | (b << 701), 701) for b in (0, 1))-ref[701-i][bit]
        assert min(release, later) >= 0
        result.append((release, later))
    return result, ref[36][bit]-ref[36][1-bit]


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    for s, site, v, truth in inputs(Path(sys.argv[1])):
        for i in (655, 659, 660, 661):
            rows, gap = excess(v[:1404], i, truth)
            if len(rows) > 1:
                print(s, site, i, gap, rows, flush=True)
