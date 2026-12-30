# SPDX-License-Identifier: GPL-3.0-or-later
"""Measure coded-symbol proximity of retained training paths. No selection."""
from pathlib import Path
from tempfile import TemporaryDirectory
import numpy as np
from list514 import digits
import width604ig as wide


def encode(words):
    bits = (np.asarray(words, dtype=np.int64)[:, None] >> np.arange(39, -1, -1)) & 1
    return digits(np.roll(bits, -6, axis=1))


def proximity(rows, truth):
    words = [v for v, _ in rows]
    if len(set(words)) != len(words) or len(rows) < 2:
        raise ValueError('distinct labels required')
    anchor = next(i for i, (_, output) in enumerate(rows) if output == truth)
    labels = encode(words+[truth])
    distance = np.count_nonzero(labels[:-1] != labels[-1], axis=1)
    gap = np.count_nonzero(labels[:-1] != labels[anchor], axis=1)
    if np.count_nonzero(gap == 0) != 1:
        raise ValueError('nonunique anchor')
    near = int(gap[gap > 0].min())
    errors = [(y ^ truth).bit_count() for (_, y), g in zip(rows, gap) if g == near]
    bit = [(v ^ truth).bit_count() for v in words]
    return (anchor//48, 1+anchor%48, bit[anchor], min(bit), int(distance[anchor]),
            int(distance.min()), near, len(errors), errors.count(0), min(errors), max(errors))


def report(seed, out, trace):
    ref = bytes.fromhex(out.splitlines()[0])
    results = {}
    for i in wide.ib.EXPECTED[seed]:
        rows = [s.split() for s in trace.splitlines() if s.split()[1] == str(i)]
        def read(label):
            return [(int(f[2]), *(int(w, 16) for w in f[3:])) for f in rows if f[0] == label]
        paths, extended = read('View'), read('Wide')
        extra = wide.split(paths, extended)
        raw = {v: b for _, v, a, b in paths}
        raw.update({v: b for v, a, b, c in extra})
        ordered = [(v, raw[v]) for _, v, *_ in extended]
        target = ref[5*i:5*i+5]
        if len(target) != 5:
            raise ValueError('not a full word')
        results[i] = proximity(ordered, int.from_bytes(target, 'big'))
        print(seed, i, results[i])
    return results


if __name__ == '__main__':
    with TemporaryDirectory() as tmp:
        d = Path(tmp)
        wide.build(d/'trace')
        for args in wide.ib.inputs():
            seed = int(args[0])
            if seed in wide.mid.SEEDS:
                out, log, _ = wide.ib.hy.paired(d/'trace', args, d/'wave')
                wide.ib.assess(seed, out, log)
                wide.mid.report(seed, out, log)
                wide.report(seed, out, log)
                report(seed, out, log)
