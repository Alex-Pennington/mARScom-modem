"""Measure rolling output as successive steps after the 973 interval are restored."""
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

from context973 import build, delta, mix, observe, replay, vectors

BITS = (673, 677, 678, 680, 682, 684)


def extensions(zero, neg):
    mid = tuple(mix(neg, zero, 7))
    for n in range(14):
        stop = 1412 + 2*n
        yield mid[:1412] + zero[1412:stop] + mid[stop:]


def verify(exe, truth, rows, control):
    native = replay(exe, truth, rows)
    for v, bad in zip(rows, native, strict=True):
        early, best, _ = observe(v, 1920)
        assert sorted(i ^ 7 for i in delta(early, truth)) == bad
        if control:
            assert early == best == truth
        yield early, best


def run(exe, folder):
    for seed in (9680101, 9680102):
        truth, zero, neg = vectors(folder, seed)
        rows = list(extensions(zero, neg))
        ref, full, _ = observe(zero, 1920)
        previous = set()
        for n, (early, best) in enumerate(verify(exe, truth, rows, seed == 9680102)):
            diff = set(delta(early, ref))
            assert best == full
            if seed == 9680101 and n == 0:
                assert diff == set(BITS)
            if n:
                assert all(j+34 >= 705+n for j in diff ^ previous)
            print(seed, n, len(delta(early, truth)), delta(best, full),
                  sorted(diff), sorted(diff-previous) if n else [])
            previous = diff
        assert not previous


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    with TemporaryDirectory() as tmp:
        run(build(Path(sys.argv[1]).resolve(), Path(tmp)), Path(sys.argv[2]))
