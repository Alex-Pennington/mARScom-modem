# SPDX-License-Identifier: GPL-3.0-or-later
"""Explain the first forced-gap divergence by extending 692 by one step."""
from competitor1101 import Path, sys, inputs, forced, constrained, path_cost
from window1109 import erase


def extend(v, t, i):
    v = v[:1388]
    history = list(forced(v, i))[-2:]
    bit = (t >> i) & 1
    paths = []
    for b in (bit, 1-bit):
        prev, n, old = constrained(v[:-2], i, b)
        cost, m, word = constrained(v, i, b)
        assert prev == history[0][b] == path_cost(v, old, 692)
        assert cost == history[1][b] == path_cost(v, word, 693)
        inc = min(path_cost(v, old | (a << 693), 693) for a in (0, 1))-prev
        saved = prev+inc-cost
        assert saved >= 0
        if n == m == 1:
            assert bool(saved) == (old != word & ((1 << 693)-1))
        paths.append((inc, saved, n, m, old, word))
    x, y = paths
    before, after = [p[1-bit]-p[bit] for p in history]
    assert after-before == y[0]-x[0]-y[1]+x[1]
    return before, after, paths


def compare(v, t):
    ids = (655, 659, 660, 661)
    for k in (1380, 1382):
        lookup = {}
        for i in ids:
            before, after, paths = extend(erase(v, k), t, i)
            out = []
            for inc, saved, n, m, a, b in paths:
                pair = [lookup.setdefault((j, x), len(lookup)) for j, x in enumerate((a, b))]
                out.append((inc, saved, n, m, *pair))
            print(k, i, before, after, *out, flush=True)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    for seed, site, v, t in inputs(Path(sys.argv[1])):
        print(seed, site)
        compare(v, t)
