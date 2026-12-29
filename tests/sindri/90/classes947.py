"""Classify coordinate changes without using truth or decoder output."""
from itertools import combinations
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

from metric916 import replay
from swap946 import ERRORS, build, exchange, read


def partition(base, delay):
    groups = dict(F=set(), M=set(), Z=set())
    for i in range(1260, 1440):
        x, y = base[i], delay[i]
        if x != y:
            key = 'F' if x*y < 0 else 'M' if x*y > 0 else 'Z'
            groups[key].add(i)
    return groups


def split_values(exe, truth, base, delay):
    # An opposite-sign coordinate can also change magnitude. Hold one fixed.
    rows = []
    for src, dst in ((delay, base), (base, delay)):
        for use_sign in (True, False):
            row = list(dst)
            for i in range(1260, 1440):
                assert src[i] and dst[i]
                sign, magnitude = (src[i], dst[i]) if use_sign else (dst[i], src[i])
                row[i] = abs(magnitude) if sign > 0 else -abs(magnitude)
            rows.append(row)
    for label, msb in zip(('forward sign', 'forward magnitude', 'reverse sign',
                           'reverse magnitude'), replay(exe, truth, rows), strict=True):
        print(label, sorted(i ^ 7 for i in msb))


def run(exe, folder):
    for seed, expected in ERRORS.items():
        truth, base = read(folder, f'{seed}-base')
        ref, delay = read(folder, f'{seed}-delay')
        assert truth == ref
        groups = partition(base, delay)
        print(seed, {k:len(v) for k, v in groups.items()})
        active = [k for k in groups if groups[k]]
        labels = [''.join(c) for n in range(1, len(active)) for c in combinations(active, n)]
        masks = [set().union(*(groups[k] for k in label)) for label in labels]
        out = exchange(exe, truth, base, delay, masks)
        for i, label in enumerate(labels):
            forward, reverse = out[2*i:2*i+2]
            print(label, forward, reverse, forward == expected and not reverse)
        split_values(exe, truth, base, delay)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    with TemporaryDirectory() as tmp:
        run(build(Path(sys.argv[1]).resolve(), Path(tmp)), Path(sys.argv[2]))
