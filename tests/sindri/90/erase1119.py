# SPDX-License-Identifier: GPL-3.0-or-later
"""Zero 1401 and measure both forced sides at 700."""
from survive1115 import Path, sys, inputs, forced, minima
from window1109 import erase


def measure(v, bit, t):
    correct = (t >> bit) & 1
    q = list(forced(v, bit))[-1]
    out = []
    for b in (correct, 1-correct):
        val, paths = minima(v, bit, b)
        assert val == q[b]
        out.append((val, set(paths)))
    return out


def changes(v, i, t):
    before = measure(v, i, t)
    after = measure(erase(v, 1401), i, t)
    def gap(pair):
        return pair[1][0]-pair[0][0]
    diff = [(b-a, len(x), len(y), len(x & y))
            for (a, x), (b, y) in zip(before, after)]
    assert gap(after)-gap(before) == diff[1][0]-diff[0][0]
    return gap(before), gap(after), diff


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    for seed, site, v, t in inputs(Path(sys.argv[1])):
        for i in (655, 659, 660, 661):
            print(seed, site, i, *changes(v[:1402], i, t), flush=True)
