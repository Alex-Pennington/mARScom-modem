# SPDX-License-Identifier: GPL-3.0-or-later
"""Trace every minimum at 700 and score both one-step extensions."""
from delay1113 import sys, Path, inputs, forced, EDGES, path_cost, trace
from competitor1101 import differences


def minima(v, i, bit):
    prev = {0: 0}
    links = []
    for j, (u, w) in enumerate(zip(v[::2], v[1::2], strict=True)):
        costs, back = {}, {}
        for s, b, t, x, y in EDGES:
            if s not in prev or (i == j and b != bit):
                continue
            val = prev[s]+2*(u*x+w*y)
            if t not in costs or val < costs[t]:
                costs[t] = val
                back[t] = [(s, b)]
            elif val == costs[t]:
                back[t].append((s, b))
        links.append(back)
        prev = costs
    low = min(prev.values())
    paths = [(s, 0) for s, value in prev.items() if value == low]
    for j in reversed(range(len(links))):
        paths = [(s, p | (b << j)) for t, p in paths for s, b in links[j][t]]
    assert all(s == 0 and path_cost(v, p, len(links)-1) == low for s, p in paths)
    words = sorted({p for _, p in paths})
    assert len(words) == len(paths)
    return low, words


def check(v, i, truth):
    ref = list(forced(v, i))[-2:]
    bit = (truth >> i) & 1
    out = []
    for b in (bit, 1-bit):
        low, words = minima(v[:-2], i, b)
        old, new = trace(v, i, b)[-2:]
        assert low == old[0] == ref[0][b] and len(words) == old[1] and old[2] in words
        assert new[0] == ref[1][b]
        extra = [[path_cost(v, p | (a << 701), 701)-new[0] for a in (0, 1)] for p in words]
        assert min(map(min, extra)) >= 0
        if new[1] == 1:
            assert (new[2] & ((1 << 701)-1) in words) == (min(map(min, extra)) == 0)
        change = [differences(words[0], p, 701) for p in words[1:]]
        out.append((len(words), new[1], change, extra))
    return out


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    for s, site, v, t in inputs(Path(sys.argv[1])):
        for i in (655, 659, 660, 661):
            print(s, site, i, *check(v[:1404], i, t), flush=True)
