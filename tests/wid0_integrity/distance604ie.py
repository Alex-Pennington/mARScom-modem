# SPDX-License-Identifier: GPL-3.0-or-later
"""Measure same-training distance without using target bits to build a list."""
from pathlib import Path
from tempfile import TemporaryDirectory
import access604ib as ib
from marker604hz import EOM


def compare(paths, truth):
    # A closed path starts in the state encoded by its six leading transmitted bits.
    if len(paths) != 1536 or any(n != j+1 or w >> 34 != j//24
                                 for j, (n, w, a, b) in enumerate(paths)):
        raise ValueError('wrong start state or path order')
    buckets = [[] for _ in range(41)]
    for n, w, a, b in paths:
        buckets[(a ^ b).bit_count()].append((w >> 34, a, b))
    left, right, states = set(), set(), set()
    first = None
    for d, group in enumerate(buckets):
        for state, a, b in group:
            left.add(a)
            right.add(b)
            if truth in (a, b):
                states.add(state)
        if states and first is None:
            first = d, len(left), len(right), len(left | right), len(states)
        if d == 2:
            near = len(left | right), len(states)
    return first, near, len(states)


def report(seed, out, log):
    truth = bytes.fromhex(out.splitlines()[0])+EOM
    results = {}
    for i in ib.EXPECTED[seed]:
        rows = [(int(f[2]), *(int(x, 16) for x in f[3:])) for f in
                (s.split() for s in log.splitlines()) if f[:2] == ['View', str(i)]]
        target = truth[5*i:5*i+5]
        if len(target) != 5:
            raise ValueError('partial target')
        results[i] = compare(rows, int.from_bytes(target, 'big'))
        print(seed, i, results[i])
    return results


if __name__ == '__main__':
    with TemporaryDirectory() as tmp:
        d = Path(tmp)
        ib.build(d/'trace')
        for args in ib.inputs():
            out, log, _ = ib.hy.paired(d/'trace', args, d/'wave')
            ib.assess(int(args[0]), out, log)
            report(int(args[0]), out, log)
