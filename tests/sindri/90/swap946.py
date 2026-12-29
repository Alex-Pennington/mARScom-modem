"""Exchange matched clean-decision and wrong-decision soft values before Viterbi."""
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

from metric916 import build, read, replay

ERRORS = {
    9400101: [657, 658, 660, 661, 666, 669, 670, 672, 673, 678, 680, 682],
    9400102: [697, 698, 701, 702, 703, 706],
}


def exchange(exe, truth, base, delay, masks):
    rows = []
    for mask in masks:
        for src, dst in ((delay, base), (base, delay)):
            rows.append([a if j in mask else b
                         for j, (a, b) in enumerate(zip(src, dst, strict=True))])
    return [sorted(j ^ 7 for j in errors) for errors in replay(exe, truth, rows)]


def run(exe, folder):
    for seed, expected in ERRORS.items():
        truth, base = read(folder, f'{seed}-base')
        ref, delay = read(folder, f'{seed}-delay')
        assert truth == ref
        changed = {i for i, (a, b) in enumerate(zip(base, delay, strict=True)) if a != b}
        masks = [set(), set(range(1260, 1440)), set(range(1260, 1350)), set(range(1350, 1440))]
        out = exchange(exe, truth, base, delay, masks)
        assert out[:2] == [[], expected]
        print(seed, 'outside', len(changed - masks[1]))
        for j, mask in enumerate(masks):
            print(j, len(mask & changed), out[2*j], out[2*j+1])


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    with TemporaryDirectory() as tmp:
        run(build(Path(sys.argv[1]).resolve(), Path(tmp)), Path(sys.argv[2]))
