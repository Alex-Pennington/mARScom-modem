# SPDX-License-Identifier: GPL-3.0-or-later
"""First release of strict sign-agreement decisions that ends a vote exclusion."""
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np

import ties604ja as t

c = t.c


def order(left, right):
    return [i for _, i in sorted((abs(x-y), i)
            for i, (x, y) in enumerate(zip(left, right, strict=True)) if x != y)]


def bracket(n, low, high, evaluate):
    """The attainable count cannot decrease and the forced count cannot increase."""
    if n < 1 or low[0] > low[1] or high[0] <= high[1]:
        raise ValueError('endpoints do not bracket a crossing')
    a, b = 0, n
    while b-a > 1:
        k = (a+b)//2
        pair = evaluate(k)
        if not (low[0] <= pair[0] <= high[0] and low[1] >= pair[1] >= high[1]):
            raise ValueError('non-monotone counts')
        if pair[0] > pair[1]:
            b, high = k, pair
        else:
            a, low = k, pair
    return b, low, high


def witness(truth, leader, rows, results):
    """Hindsight only. Reach truth and simultaneously minimize the old leader."""
    from collections import Counter
    if (truth == leader or len(results) != len(rows)+sum(w == leader for w, _ in rows)
            or any(k != 1 for w, k in [*rows, *results])):
        raise ValueError('missing or ambiguous winners')
    top = iter(results[len(rows):])
    selected = Counter()
    for (w, _), (optimistic, _) in zip(rows, results[:len(rows)], strict=True):
        fallback = next(top)[0] if w == leader else w
        selected[truth if optimistic == truth else fallback] += 1
    return (selected[truth], selected[leader],
            max((n for w, n in selected.items() if w != truth), default=0))


def locate(exe, key, truth, raw, full, prior, base_votes):
    base, other, ties = t.endpoints(raw, full)
    if (c.vote.evaluate(prior, truth) != c.vote.EXPECTED[key[0]][0][key[1]][0]
            or (ties, *t.z.analyze(prior, base_votes, truth)) != t.z.EXPECTED[key][1:]
            or c.vote.tally(prior)[2] != c.vote.tally(base_votes)[2]):
        raise ValueError('leader or votes differ')
    strict = order(t.z.agreement(raw), t.z.agreement(full))
    if set(range(40))-set(strict) != set(t.DIGITS[key]):
        raise ValueError('unexpected tied digits')
    start, end = t.EXPECTED[key], t.reach.EXPECTED[key]
    wire = t.reach.cube.WIRE

    counts = {}

    def check(k):
        free = np.isin(wire, strict[:k])
        a, b = np.where(free, raw, base), np.where(free, full, other)
        leader, possible, forced, results = t.reach.evaluate(exe, truth, a, b, base_votes)
        if leader != c.vote.tally(prior)[2]:
            raise ValueError('wrong identity')
        counts[k] = witness(truth, leader, base_votes, results)
        if counts[k][:2] != (len(possible), len(forced)):
            raise ValueError('unverified assignment')
        return len(possible), len(forced)

    # With all digits free the floor depends on the wrong word, not on
    # which feasible assignment supplied it. Both baseline leaders coincide.
    k, before, after = bracket(len(strict), (start[1], start[3]), (end[0], end[3]), check)
    if k not in counts:
        check(k)
    return k, strict[k-1], before, after, counts[k][2]


def measure(exe, seed, out, log, fetch, solve):
    for w, truth, _, _, _, full, _, raw in c.vote.paired(seed, out, log):
        if (seed, w) in t.KEYS:
            prior = fetch(w, c.vote.switched(full, raw))
            current = solve(w, t.endpoints(raw, full)[0])
            yield w, locate(exe, (seed, w), truth, raw, full, prior, current)


EXPECTED = {(40126412, 8): (25, 22, (2, 2), (7, 2), 112),
            (40126433, 5): (27, 6, (154, 162), (155, 152), 152)}


if __name__ == '__main__':
    with TemporaryDirectory() as tmp:
        root = Path(tmp)
        c.vote.depth.build(root/'trace')
        c.vote.build(root/'vote')
        for seed, _ in t.KEYS:
            args, = [a for a in c.vote.depth.ib.inputs() if int(a[0]) == seed]
            out, log, _ = c.vote.depth.ib.hy.paired(root/'trace', args, root/'wave')
            def solve(w, data):
                return c.vote.winners(root/'vote', data)
            [(w, result)] = measure(root/'vote', seed, out, log, solve, solve)
            if result != EXPECTED[seed, w]:
                raise ValueError('prefix evidence changed')
            print('Boundary', seed, w, result)
