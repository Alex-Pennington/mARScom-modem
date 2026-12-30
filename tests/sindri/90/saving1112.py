# SPDX-License-Identifier: GPL-3.0-or-later
"""Separate prefix cost and branch savings, then track the wrong prefix."""
from competitor1101 import Path, sys, inputs, forced, constrained, path_cost, split, EDGES
from window1109 import erase


def continuation(v, word):
    edges = {(s, b): t for s, b, t, _, _ in EDGES}
    s = 0
    for i in range(694):
        s = edges[s, (word >> i) & 1]
    live = {s: path_cost(v, word, 693)}
    yield min(live.values())
    for u, w in zip(v[1388::2], v[1389::2], strict=True):
        nxt = {}
        for s, _, t, x, y in EDGES:
            if s in live:
                cost = live[s]+2*(u*x+w*y)
                if t not in nxt or cost < nxt[t]:
                    nxt[t] = cost
        live = nxt
        yield min(live.values())


def check(v, t, i):
    b = (t >> i) & 1
    old, n, prior = constrained(v[:1386], i, b)
    now, m, new = constrained(v[:1388], i, b)
    wc, k, wrong = constrained(v[:1388], i, 1-b)
    assert n == m == k == 1
    ext, w = min((path_cost(v, prior | (a << 693), 693), prior | (a << 693))
                 for a in (0, 1))
    penalty = path_cost(v, new, 692)-old
    branch = [(j, d) for j, d in split(v[:1388], w, new) if j >= 1386]
    assert penalty >= 0 and sum(d for _, d in branch)-penalty == ext-now
    history = list(forced(v, i))[693-i:]
    assert history[0][b] == now and history[0][1-b] == wc
    prefix = list(continuation(v, wrong))
    assert len(history) == len(prefix) and prefix[0] == wc
    excess = [cost-row[1-b] for cost, row in zip(prefix, history)]
    assert min(excess) >= 0
    first = next((j for j, d in enumerate(excess, 693) if d), None)
    # A different wrong predecessor can win before the bit is correct.
    gap = [row[1-b]-row[b] for row in history]
    first_ok = next((j for j, d in enumerate(gap, 693) if d > 0), None)
    stable = max((j for j, d in enumerate(gap, 693) if d <= 0), default=692)+1
    return penalty, branch, ext-now, first, first_ok, stable if stable < 693+len(gap) else None


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    for seed, site, v, truth in inputs(Path(sys.argv[1])):
        for k in (1380, 1382):
            x = erase(v, k)
            print(seed, site, k, *[check(x, truth, i) for i in (655, 659, 660, 661)], flush=True)
