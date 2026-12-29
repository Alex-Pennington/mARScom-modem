"""Factor pre-event and post-event context around the unchanged zero interval."""
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

from groups972 import build, mix, observe, replay, vectors


def delta(x, y):
    return [i for i, (a, b) in enumerate(zip(x, y, strict=True)) if a != b]


def run(exe, folder):
    for seed in (9680101, 9680102):
        truth, zero, neg = vectors(folder, seed)
        mid = tuple(mix(neg, zero, 7))
        rows = [mid, zero[:1264]+mid[1264:], mid[:1412]+zero[1412:], zero]
        rows += [mid[:1412]+zero[1412:1438]+mid[1438:], mid[:1438]+zero[1438:]]
        assert all(v[1264:1412] == zero[1264:1412] for v in rows)
        native = replay(exe, truth, rows)
        ref, full, _ = observe(zero, 1920)
        for label, v, bad in zip(('none', 'left', 'right', 'both', 'first13', 'later'), rows, native, strict=True):
            emitted, best, _ = observe(v, 1920)
            assert sorted(i^7 for i in delta(emitted, truth)) == bad
            diff = delta(emitted, ref)
            if seed == 9680102:
                assert emitted == best == truth
            print(seed, label, len(bad), len(delta(best,truth)), diff, delta(best, full),
                  [(j,j+34) for j in diff])


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    with TemporaryDirectory() as tmp:
        run(build(Path(sys.argv[1]).resolve(), Path(tmp)), Path(sys.argv[2]))
