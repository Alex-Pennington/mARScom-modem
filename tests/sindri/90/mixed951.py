"""Measure constrained minima on the 950 forward mixed inputs."""
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

from cross949 import best, costs, observe, replay, rivals
from mask950 import build, inputs, support


def mix(base, delay, mask):
    return [delay[i] if i in mask else a for i, a in enumerate(base)]


def run(exe, folder):
    for seed, truth, base, delay, idx, pairs in inputs(folder):
        mask = set.union(*map(support, pairs))
        v = mix(base, delay, mask)
        native = sorted(i ^ 7 for i in replay(exe, truth, [v])[0])
        emitted, final, _ = observe(v, 1920)
        assert native == [i for i, x in enumerate(emitted) if x != truth[i]]
        print(seed, native, [i for i, x in enumerate(final) if x != truth[i]])
        for bit in ([idx] if idx == 657 else [693, 694, idx]):
            mixed = rivals(v, truth, bit)
            fixed = [rivals(src, truth, bit) for src in (base, delay)]
            for step, decoded in ((bit+34, emitted), (1919, final)):
                a = costs(mixed[step], v)
                assert min(a) == best(v[:2*step+2])[0]
                assert a[0] != a[1] and (a[1] < a[0]) == (decoded[bit] != truth[bit])
                extra = [[x-y for x, y in zip(costs(src[step], v), a)] for src in fixed]
                assert all(x >= 0 for row in extra for x in row)
                print(bit, step, a[1]-a[0], extra, sorted(i-1260 for i in support(mixed[step])-mask))


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    with TemporaryDirectory() as tmp:
        run(build(Path(sys.argv[1]).resolve(), Path(tmp)), Path(sys.argv[2]))
