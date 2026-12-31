# SPDX-License-Identifier: GPL-3.0-or-later
"""Place exact bounds on all tie choices of the normalized agreement rule."""
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np

import coherence604iz as z

c = z.c
reach = z.common.x.reach
KEYS = ((40126412, 8), (40126433, 5))


def endpoints(raw, full):
    if raw.shape != full.shape:
        raise ValueError('unaligned observations')
    left, right = z.agreement(raw), z.agreement(full)
    keep = np.array([b > a for a, b in zip(left, right)])
    free = np.array([a == b for a, b in zip(left, right)])
    wire = reach.cube.WIRE
    base = np.where(keep[wire], full, raw)
    other = np.where(free[wire], full, base)
    return base, other, int(free.sum())


def inspect(exe, seed, out, log, fetch, solve):
    for w, truth, _, _, _, full, _, raw in c.vote.paired(seed, out, log):
        if (seed, w) not in KEYS:
            continue
        base, other, ties = endpoints(raw, full)
        changed = (base != other).sum(axis=0)
        if not np.all((changed == 0) | (changed == len(base))):
            raise ValueError('different exposure')
        varied = tuple(sorted(set(reach.cube.WIRE[changed > 0].tolist())))
        raw_scores = z.agreement(raw)
        if (varied != DIGITS[seed, w] or len(varied) != ties
                or (changed > 0).sum() != 2*ties
                or any(raw_scores[j] != 1 for j in varied)):
            raise ValueError('different tie positions')
        baseline = solve(w, base)
        prior = fetch(w, c.vote.switched(full, raw))
        if (c.vote.evaluate(prior, truth) != c.vote.EXPECTED[seed][0][w][0]
                or (ties, *z.analyze(prior, baseline, truth)) != z.EXPECTED[seed, w][1:]):
            raise ValueError('baseline differs')
        leader, possible, forced, results = reach.evaluate(exe, truth, base, other, baseline)
        if leader != c.vote.tally(baseline)[2]:
            raise ValueError('not the same wrong leader')
        positions = [i for i, (v, _) in enumerate(baseline) if v == leader]
        # Check both extrema with the independent arbitrary-precision trellis.
        for i in (0, len(base)-1):
            a, b = reach.cube.endpoints(base[i], other[i])
            if reach.checked(reach.cube.favorable(truth, a, b)) != tuple(results[i]):
                raise ValueError('optimistic anchor changed')
        for i in (0, len(positions)-1):
            p = positions[i]
            a, b = reach.cube.endpoints(-base[p], -other[p])
            values = [-x for x in reach.cube.favorable(leader, a, b)]
            if reach.checked(values) != tuple(results[len(base)+i]):
                raise ValueError('adverse anchor changed')
        yield w, (ties, len(possible), len(positions), len(forced), len(forced)-len(possible))


DIGITS = {(40126412, 8): (0, 3, 4, 5), (40126433, 5): (25, 35)}
EXPECTED = {(40126412, 8): (4, 0, 175, 175, 175),
            (40126433, 5): (2, 72, 298, 298, 226)}


def report(exe, seed, out, log, fetch, solve):
    [(word, result)] = inspect(exe, seed, out, log, fetch, solve)
    if result != EXPECTED[seed, word] or result[-1] < 0:
        raise ValueError('changed bound')
    print('Ties', seed, word, result)


if __name__ == '__main__':
    with TemporaryDirectory() as tmp:
        root = Path(tmp)
        c.vote.depth.build(root/'trace')
        c.vote.build(root/'vote')
        for seed, _ in KEYS:
            args, = [a for a in c.vote.depth.ib.inputs() if int(a[0]) == seed]
            out, log, _ = c.vote.depth.ib.hy.paired(root/'trace', args, root/'wave')
            def solve(w, data):
                return c.vote.winners(root/'vote', data)
            report(root/'vote', seed, out, log, solve, solve)
