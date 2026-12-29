"""Cross-score the bit-constrained competing paths from each member of a pair."""
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

from metric916 import build, read, replay
from release948 import best, constrained, observe
from swap946 import ERRORS


def costs(pair, v):
    return [sum(2*a*b for a, b in zip(code, v[:len(code)], strict=True)) for _, code in pair]


def rivals(v, truth, idx):
    good = constrained(v, idx, truth[idx])
    bad = constrained(v, idx, 1-truth[idx])
    return {step: (good[step], bad[step]) for step in good}


def audit(exe, seed, truth, base, delay, expected):
    idx = min(expected)
    data = (base, delay)
    native = [sorted(i ^ 7 for i in row) for row in replay(exe, truth, data)]
    assert native == [[], expected]
    paths = [rivals(v, truth, idx) for v in data]
    for side, v in enumerate(data):
        emitted, final, _ = observe(v, 1920)
        assert native[side] == [j for j, bit in enumerate(emitted) if bit != truth[j]]
        for step, decoded in ((idx+34, emitted), (1919, final)):
            own = paths[side][step]
            other = paths[1-side][step]
            a, b = costs(own, v), costs(other, v)
            assert a == [d for d, _ in own]
            assert min(a) == best(v[:2*step+2])[0]
            assert all(x >= y for x, y in zip(b, a))
            if a[0] != a[1]:
                assert (decoded[idx] != truth[idx]) == (a[1] < a[0])
            print(seed, idx, step, ('base', 'delay')[side], a[1]-a[0], b[1]-b[0],
                  [x-y for x, y in zip(b, a)],
                  [sum(p!=q for p, q in zip(x[1], y[1], strict=True)) for x, y in zip(own, other)])


def run(exe, folder):
    for seed, expected in ERRORS.items():
        truth, base = read(folder, f'{seed}-base')
        ref, delay = read(folder, f'{seed}-delay')
        assert truth == ref
        audit(exe, seed, truth, base, delay, expected)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    with TemporaryDirectory() as tmp:
        run(build(Path(sys.argv[1]).resolve(), Path(tmp)), Path(sys.argv[2]))
