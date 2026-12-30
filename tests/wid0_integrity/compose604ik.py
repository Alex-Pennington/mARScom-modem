# SPDX-License-Identifier: GPL-3.0-or-later
"""Compare individual versus simultaneous digit perturbations on matched traces."""
from pathlib import Path
from tempfile import TemporaryDirectory
import numpy as np
import edits604ii as bits
import symbols604ij as digits
from local604ih import encode


def effects():
    masks = encode([1 << (39-j) for j in range(40)])
    if not np.all(np.count_nonzero(masks, axis=1) == 10):
        raise ValueError('expected ten changes per bit')
    return [[(int(i), int(row[i])) for i in np.flatnonzero(row)] for row in masks]


def classify(changed, failed):
    if set(changed) != set(range(40)) or set(failed) != {
            (j, m) for j in range(40) for m in (1, 2, 3)}:
        raise ValueError('incomplete observations')
    counts = [sum(failed[k] for k in group) for group in effects()]
    missed = [j for j, n in enumerate(counts) if not n and changed[j]]
    false = [j for j, n in enumerate(counts) if n and not changed[j]]
    return (sum(changed.values()), sum(bool(n) for n in counts), len(missed), len(false),
            min(counts), max(counts))


EXPECTED = {(40126412, 8): (40, 40, 0, 0, 4, 10),
            (40126433, 2): (28, 40, 0, 12, 4, 9),
            (40126433, 5): (36, 39, 0, 3, 0, 6),
            (4808118, 3): (0, 0, 0, 0, 0, 0),
            (4909261, 4): (14, 10, 6, 2, 0, 1)}


def report(seed, b, d):
    out, log, digest = b
    if digest != d[2]:
        raise ValueError('unmatched waveform')
    clean = lambda trace: [s for s in trace.splitlines() if not s.startswith(('Edit ', 'Sub '))]
    if clean(log) != clean(d[1]):
        raise ValueError('different original observations')
    bits.ib.hy.match(b, d)
    bits.report(seed, out, log)
    digits.report(seed, d[0], d[1])
    ref = bytes.fromhex(out.splitlines()[0])
    results = {}
    for i in bits.ib.EXPECTED[seed]:
        state, rank = bits.ANCHORS[seed, i]
        depth = state*24 + rank
        target = int.from_bytes(ref[5*i:5*i+5], 'big')
        def entries(trace, label):
            return [s.split() for s in trace.splitlines() if s.startswith(f'{label} {i} {depth} ')]
        changed = {int(f[3]): int(f[-1], 16) != target for f in entries(log, 'Edit')}
        failed = {(int(f[3]), int(f[4])): int(f[-1], 16) != target for f in entries(d[1], 'Sub')}
        results[i] = classify(changed, failed)
        if results[i] != EXPECTED[seed, i]:
            raise ValueError('unexpected composition')
        missed = [j for j, group in enumerate(effects()) if changed[j] and not any(failed[k] for k in group)]
        print('Combined', seed, i, results[i], 'missed indices', missed)
    return results


if __name__ == '__main__':
    with TemporaryDirectory() as tmp:
        root = Path(tmp)
        bits.build(root/'bits')
        digits.build(root/'digits')
        for args in bits.ib.inputs():
            seed = int(args[0])
            if seed in bits.mid.SEEDS:
                report(seed, *(bits.ib.hy.paired(root/exe, args, root/'wave')
                               for exe in ('bits', 'digits')))
