# SPDX-License-Identifier: GPL-3.0-or-later
"""Do 692 site gaps plus the no-site increment predict the 699 split?"""
from competitor1101 import Path, sys, inputs, forced, path_cost, EDGES
from window1109 import erase

STEPS = (692, 698, 699, 700, 701)


def trace(v, i, bit):
    live = {0: (0, 1, 0)}
    out = []
    for j, (u, w) in enumerate(zip(v[::2], v[1::2], strict=True)):
        nxt = {}
        for s, b, t, x, y in EDGES:
            if s not in live or (j == i and b != bit):
                continue
            cost, n, p = live[s]
            cost += 2*(u*x+w*y)
            if t not in nxt or cost < nxt[t][0]:
                nxt[t] = cost, n, p | (b << j)
            elif cost == nxt[t][0]:
                nxt[t] = cost, n+nxt[t][1], nxt[t][2]
        live = nxt
        if j in STEPS:
            low = min(a for a, _, _ in live.values())
            opts = [(n, p) for a, n, p in live.values() if a == low]
            p = min(p for _, p in opts)
            assert low == path_cost(v, p, j)
            out.append((low, sum(n for n, _ in opts), p))
    return out


def compare(v, i, t):
    bit = (t >> i) & 1
    ref = list(forced(v, i))
    x, y = [trace(v, i, b) for b in (bit, 1-bit)]
    assert all((a[0], b[0]) == (ref[j-i][bit], ref[j-i][1-bit])
               for a, b, j in zip(x, y, STEPS, strict=True))
    return [b[0]-a[0] for a, b in zip(x, y)], [(a[1:], b[1:]) for a, b in zip(x, y)]


def report(folder):
    baseline = {}
    for seed, site, v, truth in inputs(folder):
        x = erase(v[:1404], 1380)
        for i in (655, 659, 660, 661):
            gaps, paths = compare(x, i, truth)
            if site is None:
                baseline[seed, i] = gaps, paths
            ref, old = baseline[seed, i]
            residual = [a-b-gaps[0]+ref[0] for a, b in zip(gaps, ref)]
            changed = [j for j, a, b in zip(STEPS, paths, old) if a != b]
            ties = [j for j, (a, b) in zip(STEPS, paths) if max(a[0], b[0]) > 1]
            print(seed, site, i, gaps, residual, changed, ties, flush=True)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    report(Path(sys.argv[1]))
