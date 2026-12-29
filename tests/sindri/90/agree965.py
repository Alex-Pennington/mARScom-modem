"""Check full-prefix coverage when the original emitted words agree."""
from itertools import combinations
from pathlib import Path
from random import Random
import sys

from challenge956 import candidate
from quarter957 import BAD, errors, packed, read


def pairs(folder):
    for seed, bad in BAD.items():
        for i, j in combinations(range(3), 2):
            if bad[i] != bad[j]:
                continue
            truth, a = read(folder, f'{seed}-{i}')
            ref, b = read(folder, f'{seed}-{j}')
            assert truth == ref and packed(truth) == Random(seed).randbytes(240)
            x, y = candidate(a), candidate(b)
            assert x[0] == y[0]
            assert sorted(errors(packed(truth), packed(x[0]))) == bad[i]
            yield seed, i, j, truth, a, b, x, y


if __name__ == '__main__':
    rows = list(pairs(Path(sys.argv[1])))
    assert len(rows) == 5
    for seed, i, j, truth, a, b, x, y in rows:
        words = [packed(v) for v in (x[0], x[1], y[1])]
        print(seed, i, j, len(set(words)), x[2], y[2],
              *(sorted(errors(packed(truth), w)) for w in words))
