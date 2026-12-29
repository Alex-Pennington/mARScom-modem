"""Ablate the three classes on the whole 970 interval, in both directions."""
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

from metric916 import build, replay
from polar971 import kind, observe, vectors
from count941 import best, metric


def mix(left, right, mask):
    cls = {'same': 0, 'flip': 1, 'size': 2, 'zero': 4}
    return [v if 1264 <= j < 1412 and mask & cls[kind(u, v)] else u
            for j, (u, v) in enumerate(zip(left, right, strict=True))]


def run(exe, folder):
    for seed in (9680101, 9680102):
        truth, a, b = vectors(folder, seed)
        for label, left, right in [('forward', a, b), ('reverse', b, a)]:
            rows = [mix(left, right, m) for m in range(8)]
            native = replay(exe, truth, rows)
            for mask, (v, errors) in enumerate(zip(rows, native, strict=True)):
                early, full, _ = observe(v, 1920)
                assert sorted(j^7 for j, x in enumerate(early) if truth[j] != x) == errors
                assert metric(full, v[:3840]) == best(v[:3840])[0]
                print(seed, label, mask, sum(x != y for x,y in zip(v,left)),
                      len(errors), sum(x != y for x,y in zip(full, truth, strict=True)))


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    with TemporaryDirectory() as tmp:
        run(build(Path(sys.argv[1]).resolve(), Path(tmp)), Path(sys.argv[2]))
