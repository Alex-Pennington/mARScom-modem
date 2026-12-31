# SPDX-License-Identifier: GPL-3.0-or-later
"""Bound rival votes by matching each possible loss to a distinct retained vote."""
from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory

import guard604jq as g

# Size -> (number of feasible sets, residual events, simultaneous challenges).
EXPECTED = {4: (63, 7, 34), 3: (62, 9, 47), 2: (33, 15, 60)}
# Keyed by (lexicographic subset index, threatened path). Default path is 845.
SPECIAL = {
    4: {(56, 819): 1052, (59, 819): 1052},
    3: {(28, 288): 819, (52, 288): 296},
    2: {(24, 366): 819, (8, 288): 819, (13, 288): 819,
        (1, 288): 279, (21, 288): 279, (22, 288): 279, (32, 288): 279},
}


def match(targets, kept, plan, rivals):
    """Allow concurrent losses. No path may pay for two different votes in a set."""
    if (len(set(targets)) != len(targets) or len(set(kept)) != len(kept)
            or not kept or set(plan) != set(kept)):
        raise ValueError('bad coverage')
    owner = {}
    keys = []
    for ids, i, v in kept:
        j = plan[ids, i, v]
        if (len(ids) != len(targets) or i not in targets or set(ids).intersection(targets)
                or j in targets or j in ids or owner.setdefault((ids, j), i) != i):
            raise ValueError('overlapping replacement')
        if not rivals.get(j) or len(set(rivals[j])) != len(rivals[j]):
            raise ValueError('bad replacement list')
        keys.extend((ids, i, v, j, w) for w in rivals[j])
    return keys


def finish(choices, data, n, sets, leader, found, rows):
    targets = g.WATCH[:n]
    kept = g.survivors(sets, found, rows, targets)
    count, residual, checks = EXPECTED[n]
    if (len(sets) != count or len(kept) != residual
            or [len(found[i]) for i in targets] != [1, 3, 4, 4][:n]):
        raise ValueError('different first screen')
    order = sorted(sets)
    plan = {k: SPECIAL[n].get((order.index(k[0]), k[1]), 845) for k in kept}
    owner, rivals = g.s.n.m.challengers(choices, data, endpoints=g.s.ends,
                                         indices=sorted(set(plan.values())))
    keys = match(targets, kept, plan, rivals)
    if leader != owner or len(keys) != checks:
        raise ValueError('changed rival or challenger list')
    return keys


def audit(truth, choices, data, levels):
    for n in EXPECTED:
        sets = sorted(levels[n])
        scan = g.probe(truth, choices, data, sets, g.WATCH[:n])
        leader, found = next(scan)
        rows = list(scan)
        keys = finish(choices, data, n, sets, leader, found, rows)
        g.verify_joint(keys, list(g.joint(truth, choices, data, leader, keys)))
        yield n, len(rows), Counter(k[3] for k in keys)


def report(root, truth, choices, views):
    data, levels = g.setup(root, truth, choices, views)
    for row in audit(truth, choices, data, levels):
        print(*row)


if __name__ == '__main__':
    with TemporaryDirectory() as tmp:
        g.s.d.reproduce(Path(tmp), report)
