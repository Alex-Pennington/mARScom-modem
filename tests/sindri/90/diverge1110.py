# SPDX-License-Identifier: GPL-3.0-or-later
"""Locate collateral changes in forced costs on the two erasure arms."""
from competitor1101 import Path, sys, inputs, winners, forced, constrained, path_cost, differences
from window1109 import erase


def audit(v, t, i, h):
    end = i+36
    prefix = v[:2*(end+1)]
    bit = (t >> i) & 1
    history = [pair[1-bit]-pair[bit] for pair in forced(prefix, i)]
    assert len(history) == 37
    minima = []
    for b in (bit, 1-bit):
        cost, n, path = constrained(prefix, i, b)
        assert cost == path_cost(prefix, path, end)
        minima.append((cost, n))
    assert minima[1][0]-minima[0][0] == history[-1]
    assert minima[((h[end] ^ t) >> i) & 1][0] == min(x[0] for x in minima)
    assert path_cost(prefix, h[end], end) == min(x[0] for x in minima)
    return history, minima


def compare(v, t):
    a, b = (erase(v, k) for k in (1380, 1382))
    ha, hb = winners(a), winners(b)
    assert not differences(ha[-1], hb[-1], 1920)
    for i in range(659, 662):
        x, p = audit(a, t, i, ha)
        y, q = audit(b, t, i, hb)
        first = next((i+j for j in range(37) if x[j] != y[j]), None)
        assert first is None or first >= 690
        j = i+36
        print(i, first, x[-1], y[-1], p, q, differences(ha[j], hb[j], j+1), flush=True)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    for seed, site, v, truth in inputs(Path(sys.argv[1])):
        print(seed, site)
        compare(v, truth)
