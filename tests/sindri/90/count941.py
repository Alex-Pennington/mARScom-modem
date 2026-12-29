"""Rank reference payloads across all 1920-bit paths, with no final state lock."""
from collections import Counter
from itertools import product
from pathlib import Path
import sys

import numpy as np

from agree922 import load
from metric916 import encode
from prefix918 import EDGES


def metric(bits, v):
    return sum(2*x*y for x, y in zip(encode(bits), v, strict=True))


def histogram(v, ceiling):
    # As in 805 but with absolute costs and an unrestricted final state.
    n = len(v)//2
    bound = [[10**9]*64 for _ in range(n)] + [[0]*64]
    for j in reversed(range(n)):
        u, w = v[2*j:2*j+2]
        row, after = bound[j:j+2]
        for s, _, t, a, b in EDGES:
            row[s] = min(row[s], 2*(u*a+w*b)+after[t])
    live = {0: Counter({0: 1})}
    for j in range(n):
        u, w = v[2*j:2*j+2]
        nxt = {}
        for s, counts in live.items():
            for _, _, t, a, b in EDGES[2*s:2*s+2]:
                add = 2*(u*a+w*b)
                cutoff = ceiling - bound[j+1][t] - add
                for cost, count in counts.items():
                    if cost <= cutoff:
                        nxt.setdefault(t, Counter())[cost+add] += count
        live = nxt
    totals = Counter()
    for counts in live.values():
        totals.update(counts)
    assert min(totals) == bound[0][0] and max(totals) == ceiling
    return totals


def best(v):
    # Independent reversed state numbering, explicit convolution taps.
    shifts = np.arange(128)
    def parity(taps):
        return sum((shifts >> t) & 1 for t in taps) % 2
    a = parity((0, 2, 3, 5, 6))
    b = parity((0, 1, 2, 3, 6))
    costs = np.full((64, 8), 10**9)
    costs[0, 0] = 0
    for u, w in zip(v[::2], v[1::2], strict=True):
        incoming = np.repeat(costs, 2, axis=0) + 2*(u*a+w*b)[:, None]
        both = np.concatenate((incoming[:64], incoming[64:]), axis=1)
        costs = np.partition(both, 7, axis=1)[:, :8]
    return sorted(costs.ravel().tolist())[:8]


def check():
    for v in ([0]*20, [1, -2, 3, 1]*5, list(range(-10, 10))):
        ref = metric([0, 1]*5, v)
        scores = [metric(bits, v) for bits in product((0, 1), repeat=10)]
        assert histogram(v, ref) == Counter(x for x in scores if x <= ref)
        assert best(v) == sorted(scores)[:8]


def run(folder):
    check()
    for seed in (9240101, 9400101, 9400102):
        for kind in ('intact', 'noise'):
            truth, v = load(folder/f'{seed}-{kind}')
            assert len(truth) == 1920 and len(v) == 4680
            v = v[:3840]
            ref = metric(truth, v)
            h = histogram(v, ref)
            top = best(v)
            first = [x for x in sorted(h)[:8] for _ in range(min(8, h[x]))][:8]
            assert first == [x for x in top if x <= ref]
            print(seed, kind, h.total()-h[ref], h[ref], [x-ref for x in top], flush=True)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    run(Path(sys.argv[1]))
