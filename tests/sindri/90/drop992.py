"""Attribute pairwise margins to individual 150S repetitions on 990 traces."""
from pathlib import Path
import sys

import numpy as np

from repeat990 import PINS, flip, read, sites, supports, unpack
from count941 import metric


def rows_and_rivals(held, cache):
    masks = list(supports(held))
    assert len(masks) == 2
    for seed in PINS:
        for i in range(3):
            key = f'{seed}-{i}'
            truth, v = read(held, key)
            rows = unpack((cache/key).read_bytes(), v)
            for label, mask in zip('AB', masks, strict=True):
                yield key, label, rows, truth, flip(truth, mask)


def margin(truth, rival, sums):
    v = sums[:3840].tolist()
    value = sum(sites(truth, rival, v).values())
    assert value == metric(rival, v)-metric(truth, v)
    return value


def run(held, cache):
    passing = [set(range(4)), set(range(4))]
    for key, label, rows, truth, rival in rows_and_rivals(held, cache):
        total = rows.sum(axis=1)
        parts = [margin(truth, rival, col) for col in rows.T]
        assert sum(parts) == margin(truth, rival, total)
        for clamp in (False, True):
            drops = []
            for j, col in enumerate(rows.T):
                rem = total-col
                score = margin(truth, rival, np.clip(rem, -127, 127) if clamp else rem)
                if not clamp:
                    assert score == sum(parts)-parts[j]
                if score <= 0:
                    passing[clamp].discard(j)
                drops.append(score)
            print(key, label, 'clipped' if clamp else parts, drops)
    print('strict passes (wide, clipped)', passing)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    run(*map(Path, sys.argv[1:]))
