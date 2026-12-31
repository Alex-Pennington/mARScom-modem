# SPDX-License-Identifier: GPL-3.0-or-later
"""Exclude an outright win at release 29 without assuming lower sets are feasible."""
from itertools import combinations
from pathlib import Path
from tempfile import TemporaryDirectory

import seven604jy as y
import small604jr as small

e, g = y.e, y.g
# Number of remaining sets, possible losses, required replacement checks.
EXPECTED = {1: (19, 5, 0), 2: (110, 15, 65), 3: (310, 9, 39),
            4: (498, 44, 183), 5: (488, 26, 145), 6: (299, 6, 41)}
DEFAULT = {2: 845, 3: 845, 4: 845, 5: 1500, 6: 1052}
# Lexicographic index of the named correct set and threatened leader path.
SPECIAL = {
    2: {(84, 366): 1500, (108, 366): 1052, (20, 288): 1500, (32, 288): 279,
        (42, 288): 819, (70, 288): 279, (72, 288): 279},
    3: {(252, 366): 1052, (137, 288): 819},
    4: {(294, 819): 1500, (443, 819): 1052, (455, 819): 1052},
    5: {(470, 819): 1052, (470, 845): 904,
        **{(k, 845): 1052 for k in (347, 349, 351, 360, 389)}},
    6: {(257, 845): 904, (257, 1500): 280},
}


def candidates(paths, conflicts):
    if len(paths) != 19 or tuple(sorted(set(paths))) != paths:
        raise ValueError('different universe')
    covered = [frozenset(ids) for ids in conflicts]
    if any(not a or not a <= set(paths) or len(a) != len(b)
           for a, b in zip(covered, conflicts, strict=True)):
        raise ValueError('bad conflict')
    for n, (count, _, _) in EXPECTED.items():
        sets = [ids for ids in combinations(paths, n)
                if not any(c <= frozenset(ids) for c in covered if len(c) <= n)]
        if len(sets) != count:
            raise ValueError('different coverage')
        yield n, sets


def replacements(n, sets, kept):
    if (len(sets), len(kept)) != EXPECTED[n][:2] or sets != sorted(set(sets)):
        raise ValueError('different conditions')
    indices = {k: (sets.index(k[0]), k[1]) for k in kept}
    if not SPECIAL[n].keys() <= set(indices.values()):
        raise ValueError('missing planned loss')
    return {k: SPECIAL[n].get(index, DEFAULT[n]) for k, index in indices.items()}


def obligations(n, sets, rows, leader, found, choices, data):
    targets = y.WATCH[:n]
    kept = g.survivors(sets, found, rows, targets)
    if len(kept) != EXPECTED[n][1] or [len(found[i]) for i in targets] != [1, 3, 4, 4, 4, 5][:n]:
        raise ValueError('different first screen')
    if n == 1:
        return []  # At least one other payload has a vote. Keep proofs for larger sets.
    plan = replacements(n, sets, kept)
    owner, rivals = g.s.n.m.challengers(choices, data, endpoints=e.ends,
                                         indices=sorted(set(plan.values())))
    keys = small.match(targets, kept, plan, rivals)
    if owner != leader or len(keys) != EXPECTED[n][2]:
        raise ValueError('wrong leader or replacement list')
    return keys


def report(root, truth, choices, views):
    data, paths, leader, _, conflicts, previous = y.prepare(root, truth, choices, views)
    required = []
    for n, sets in candidates(paths, conflicts):
        scan = g.probe(truth, choices, data, sets, y.WATCH[:n], endpoints=e.ends, previous=previous)
        owner, found = next(scan)
        if owner != leader:
            raise ValueError('changed leader')
        rows = list(scan)
        keys = obligations(n, sets, rows, leader, found, choices, data)
        previous.extend(rows)
        required.extend(keys)
        print(n, len(sets), len(rows), len(keys), flush=True)
    checks = list(g.joint(truth, choices, data, leader, required, endpoints=e.ends))
    g.verify_joint(required, checks)
    print('Verified joint exclusions', len(checks))


if __name__ == '__main__':
    with TemporaryDirectory() as tmp:
        e.s.d.reproduce(Path(tmp), report)
