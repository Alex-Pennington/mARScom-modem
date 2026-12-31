# SPDX-License-Identifier: GPL-3.0-or-later
"""Classify seven-path requirements and bound votes for the original wrong leader."""
from itertools import combinations
from pathlib import Path
from tempfile import TemporaryDirectory

import eight604jx as h

e, g, m = h.e, h.g, h.m
WATCH = h.WATCH[:7]
AT_RISK = {49, 71, 108}


def inventory(truth, choices, data, paths, leader, eights, conflicts, vote, rank, replay=None):
    groups = sorted(k for k in m.remaining(paths, conflicts, 6) if len(k) == 7)
    start = {k for ids in eights for k in combinations(ids, 7)}
    if len(eights) != 24 or len(groups) != 129 or len(start) != 109:
        raise ValueError('different starting coverage')
    sets, extra, counts = h.complete(truth, choices, data, paths, leader, groups, start, 7,
                                     vote, rank, replay)
    final = conflicts + extra
    if (counts != {'excluded': 12, 'witness': 4} or len(sets) != 113
            or m.c.census(paths, final, 5) != {6: 299, 7: 113, 8: 24, 9: 2}):
        raise ValueError('different seven-path census')
    return sets, final


def residual(sets, found, rows):
    events = g.survivors(sets, found, rows, WATCH)
    if (len(sets) != 113 or sets != sorted(set(sets))
            or [len(found[k]) for k in WATCH] != [1, 3, 4, 4, 4, 5, 5]
            or len(events) != 3 or {sets.index(a) for a, _, _ in events} != AT_RISK
            or any((i, v) != (280, found[280][0]) for a, i, v in events)):
        raise ValueError('different residual conditions')
    return events


def obligations(sets, found, rows, leader, choices, data):
    events = residual(sets, found, rows)
    owner, rivals = e.s.n.m.challengers(choices, data, endpoints=e.ends, indices=(1052,))
    if owner != leader or len(rivals[1052]) != 7:
        raise ValueError('different replacement')
    return list(g.obligations(events, dict.fromkeys(events, 1052), rivals, WATCH))


def prepare(root, truth, choices, views):
    data, paths, leader, eights, conflicts, previous = h.prepare(root, truth, choices, views)
    sets, final = inventory(truth, choices, data, paths, leader, eights, conflicts,
                            root/'vote', root/'rank')
    scan = g.probe(truth, choices, data, sets, WATCH, endpoints=e.ends, previous=previous)
    owner, found = next(scan)
    if owner != leader:
        raise ValueError('different leader')
    rows = list(scan)
    keys = obligations(sets, found, rows, leader, choices, data)
    g.verify_joint(keys, list(g.joint(truth, choices, data, leader, keys, endpoints=e.ends)))
    print('Sets', len(sets), 'first checks', len(rows), 'joint checks', len(keys))
    return data, paths, leader, sets, final, rows


def report(root, truth, choices, views):
    prepare(root, truth, choices, views)


if __name__ == '__main__':
    with TemporaryDirectory() as tmp:
        e.s.d.reproduce(Path(tmp), report)
