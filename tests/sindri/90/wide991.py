"""Compare uncapped 150S soft sums with stock on the six 990 traces."""
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

from count941 import best, metric
from repeat990 import PINS, read, unpack
from split979 import build, delta, verify
from support929 import observe


def records(exe, held, cache):
    for seed in PINS:
        for i in range(3):
            key = f'{seed}-{i}'
            truth, v = read(held, key)
            rows = unpack((cache/key).read_bytes(), v)
            (early, full), = verify(exe, truth, [v], seed == 9680102)
            yield key, truth, v, rows, early, full


def gap(truth, word, weights):
    v = weights[:3840]
    first, second = best(v)[:2]
    assert first == metric(word, v)
    return metric(truth, v)-first, second-first


def run(exe, held, cache):
    for key, truth, v, rows, early, full in records(exe, held, cache):
        wide = rows.sum(axis=1).tolist()
        rolling, terminal, _ = observe(wide, 1920)
        print(key, gap(truth, full, v), gap(truth, terminal, wide))
        for old, new in ((early, rolling), (full, terminal)):
            before = set(delta(old, truth))
            after = set(delta(new, truth))
            print(len(before), len(after), sorted(before-after), sorted(after-before))


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    with TemporaryDirectory() as tmp:
        run(build(Path(sys.argv[1]).resolve(), Path(tmp)), *map(Path, sys.argv[2:]))
