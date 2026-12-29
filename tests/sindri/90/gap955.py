"""Test a strict gap ordering on 954 original and first exchange decisions."""
from itertools import combinations
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

from first954 import all_pairs, best, build, initial, metric, replay
from support929 import observe


def assess(v, truth):
    a, b = best(v[:3840])[:2]
    emitted, final, _ = observe(v, 1920)
    assert metric(final, v[:3840]) == a
    return (b-a, sum(x != y for x, y in zip(emitted, truth)),
            sum(x != y for x, y in zip(final, truth)), emitted == final)


def run(exe, *folders):
    for seed, label, truth, base, src in all_pairs(*folders):
        mask, f, r = initial(base, src)
        if not mask:
            continue
        rows = [base, src, f, r]
        data = [assess(v, truth) for v in rows]
        assert [d[1] for d in data] == list(map(len, replay(exe, truth, rows)))
        print(seed, label, data)
        for target in (1, 2):
            results = []
            for x, y in combinations(data, 2):
                if bool(x[target]) == bool(y[target]):
                    continue
                right, wrong = (x, y) if not x[target] else (y, x)
                results.append(right[0]-wrong[0])
            print(target, results)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    with TemporaryDirectory() as tmp:
        run(build(Path(sys.argv[1]).resolve(), Path(tmp)), *map(Path, sys.argv[2:]))
