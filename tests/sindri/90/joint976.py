"""Compare the two rolling decisions at their own and each other's horizon."""
from itertools import product
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

from conditional975 import build, costs_at, extensions, step, vectors, verify


def joint(v, index):
    costs = [0] + [float('inf')]*63
    for j in range(index):
        costs = step(costs, v, j)
    early, late = {}, {}
    for a, b in product((0, 1), repeat=2):
        branch = step(step(costs, v, index, a), v, index+1, b)
        for j in range(index+2, index+35):
            branch = step(branch, v, j)
        early[a,b] = min(branch)
        late[a,b] = min(step(branch, v, index+35))
    for i, table in enumerate((early, late)):
        marginal = [min(c for k,c in table.items() if k[i] == bit) for bit in (0, 1)]
        assert marginal == costs_at(v, index+i)
    return early, late


def run(exe, folder):
    for seed in (9680101, 9680102):
        truth, zero, neg = vectors(folder, seed)
        rows = list(extensions(zero, neg))
        for n, (early, _) in enumerate(verify(exe, truth, rows, seed == 9680102)):
            out = tuple(early[681:683])
            ref = tuple(truth[681:683])
            tables = joint(rows[n], 681)
            regret = lambda pair: [t[pair]-min(t.values()) for t in tables]
            assert all(any(k[i] == out[i] and c == min(t.values()) for k,c in t.items())
                       for i,t in enumerate(tables))
            print(seed, n, out == ref, regret(out), regret(ref),
                  [sum(c == min(t.values()) for c in t.values()) for t in tables])


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    with TemporaryDirectory() as tmp:
        run(build(Path(sys.argv[1]).resolve(), Path(tmp)), Path(sys.argv[2]))
