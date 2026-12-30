# SPDX-License-Identifier: GPL-3.0-or-later
"""Follow the 691 wrong prefix among forced paths, including later returns."""
from survive1115 import sys, Path, inputs, forced, path_cost, minima, EDGES


def follow(v, prefix, end):
    edges = {(s, b): t for s, b, t, x, y in EDGES}
    state = 0
    for j in range(end+1):
        state = edges[state, (prefix >> j) & 1]
    live = {state: path_cost(v, prefix, end)}
    yield min(live.values())
    for u, w in zip(v[2*end+2::2], v[2*end+3::2], strict=True):
        nxt = {}
        for s, b, t, x, y in EDGES:
            if s in live:
                val = live[s]+2*(u*x+w*y)
                if t not in nxt or val < nxt[t]:
                    nxt[t] = val
        live = nxt
        yield min(live.values())


def report(v, truth):
    i = 655
    bit = 1-((truth >> i) & 1)
    ref = list(forced(v, i))[691-i:]
    low, paths = minima(v[:1384], i, bit)
    assert low == ref[0][bit] and len(paths) == 1
    excess = [cost-pair[bit] for cost, pair in zip(follow(v, paths[0], 691), ref, strict=True)]
    assert min(excess) == 0
    _, later = minima(v[:1402], i, bit)
    compare = [[path_cost(v, p, k)-ref[k-691][bit] for k in range(691, 701)] for p in later]
    assert all(min(row) >= 0 for row in compare)
    gap = [pair[bit]-pair[1-bit] for pair in ref]
    transitions = [691+k for k in range(1,len(excess)) if (excess[k-1] == 0) != (excess[k] == 0)]
    return (transitions, 691+len(excess)-1, excess[:10], compare,
            next((k for k, g in enumerate(gap, 691) if g > 0), None),
            [k for k, g in enumerate(gap, 691) if g == 0])


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    for s, site, v, t in inputs(Path(sys.argv[1])):
        print(s, site, *report(v, t))
