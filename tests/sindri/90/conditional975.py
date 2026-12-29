"""Cost of the best prefix on each side of a rolling decision."""
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

from extend974 import build, extensions, vectors, verify
from prefix918 import EDGES


def step(costs, v, j, force=None):
    u, w = v[2*j:2*j+2]
    nxt = [float('inf')]*64
    for s, bit, t, x, y in EDGES:
        if force is None or force == bit:
            c = costs[s] + 2*(u*x+w*y)
            if c < nxt[t]:
                nxt[t] = c
    return nxt


def costs_at(v, index, lag=34):
    costs = [0] + [float('inf')]*63
    for j in range(index):
        costs = step(costs, v, j)
    result = []
    for bit in (0, 1):
        branch = step(costs, v, index, bit)
        for j in range(index+1, index+lag+1):
            branch = step(branch, v, j)
        result.append(min(branch))
    return result


def run(exe, folder):
    for seed in (9680101, 9680102):
        truth, zero, neg = vectors(folder, seed)
        rows = list(extensions(zero, neg))
        for n, (early, _) in enumerate(verify(exe, truth, rows, seed == 9680102)):
            gaps = []
            for j in (681, 682):
                c = costs_at(rows[n], j)
                assert c[early[j]] == min(c)
                gaps.append(c[1-truth[j]] - c[truth[j]])
            print(seed, n, *gaps, *(early[j] != truth[j] for j in (681, 682)))


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    with TemporaryDirectory() as tmp:
        run(build(Path(sys.argv[1]).resolve(), Path(tmp)), Path(sys.argv[2]))
