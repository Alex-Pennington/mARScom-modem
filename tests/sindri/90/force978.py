"""Force the 977 exceptions at both horizons. Also retain wrong one-sided cases."""
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

from scan977 import BAD, bit, build, horizons, joint, read, verify


def exceptions(exe, folder, keys):
    for seed, index in keys:
        truth, v = read(folder, f'{seed}-{index}')
        (early,_), = verify(exe, truth, [v], False)
        for j, (a,b) in enumerate(horizons(v)):
            out = tuple(early[j:j+2])
            if a & b & bit(*out):
                continue
            tables = joint(v, j)
            winners = []
            for table, mask in zip(tables, (a,b)):
                assert mask.bit_count() == 1
                pair = min(table, key=table.get)
                assert mask == bit(*pair)
                winners.append(pair)
            ref = tuple(truth[j:j+2])
            yield seed, index, j, ref, out, winners, tables


def describe(ref, out, winners, tables):
    # Normalize 00 to the emitted pair, not to truth. Index = 2*first XOR + second XOR.
    def label(pair):
        return 2*(pair[0]^out[0]) + (pair[1]^out[1])
    def excess(t):
        return [t[k]-min(t.values()) for k in sorted(t, key=label)]
    return label(ref), [label(k) for k in winners], [excess(t) for t in tables]


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    with TemporaryDirectory() as tmp:
        exe = build(Path(sys.argv[1]).resolve(), Path(tmp))
        keys = [(seed, index) for seed in BAD for index in range(3)]
        rows = list(exceptions(exe, Path(sys.argv[2]), keys))
        assert len(rows) == 12
        for s,i,j,*case in rows:
            print(s,i,j,*describe(*case))
