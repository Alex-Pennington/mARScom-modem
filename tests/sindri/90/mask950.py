"""Swap the coded support of the competing paths at first error release."""
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

from cross949 import ERRORS, build, costs, read, rivals
from swap946 import exchange


def support(pair):
    return {i for i, (x, y) in enumerate(zip(pair[0][1], pair[1][1], strict=True)) if x != y}


def margin(pair, v):
    x, y = costs(pair, v)
    return y-x


def inputs(folder):
    for seed, expected in ERRORS.items():
        truth, base = read(folder, f'{seed}-base')
        ref, delay = read(folder, f'{seed}-delay')
        assert truth == ref
        idx = min(expected)
        pairs = [rivals(v, truth, idx)[idx+34] for v in (base, delay)]
        yield seed, truth, base, delay, idx, pairs


def run(exe, folder):
    for seed, truth, base, delay, idx, pairs in inputs(folder):
        left, right = map(support, pairs)
        masks = list(dict.fromkeys(map(frozenset, (left, right, left|right))))
        out = exchange(exe, truth, base, delay, masks)
        print(seed, 'base only, shared, delayed only', len(left-right), len(left&right), len(right-left))
        for j, mask in enumerate(masks):
            for side, (src, dst) in enumerate(((delay, base), (base, delay))):
                v = [src[i] if i in mask else x for i, x in enumerate(dst)]
                scores = [margin(p, v) for p in pairs]
                for p, value in zip(pairs, scores):
                    if support(p) <= mask:
                        assert value == margin(p, src)
                errors = out[2*j+side]
                print(j, ('forward', 'reverse')[side], len(mask), scores, idx in errors, errors)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    with TemporaryDirectory() as tmp:
        run(build(Path(sys.argv[1]).resolve(), Path(tmp)), Path(sys.argv[2]))
