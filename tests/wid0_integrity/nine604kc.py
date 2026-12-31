# SPDX-License-Identifier: GPL-3.0-or-later
"""Set coverage and common wrong leader at the release-30 maximum."""
from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory

import bound604kb as b

k = b.k
w, g = k.w, k.w.g


def classify(data, truth, paths, cuts, solve):
    groups = sorted(b.survivors(paths, cuts, 9))
    if len(groups) != 141 or any(len(ids) != 9 for ids in groups) or not set(w.SETS) <= set(groups):
        raise ValueError('wrong initial sets')
    extra, tried = [], 0
    for ids in groups:
        if ids in w.SETS or any(set(u) <= set(ids) for u in extra):
            continue
        tag, proof = solve(ids)
        if tag != 'excluded':
            raise ValueError('unresolved or new witness requiring a full tally')
        extra.extend(b.reduce_proof(data, truth, ids, proof))
        tried += 1
    final = cuts+extra
    counts = Counter(map(len, b.survivors(paths, final, 8)))
    if (set(b.survivors(paths, final, 9)) != set(w.SETS) or counts != {8: 142, 9: 2}
            or tried != 44):
        raise ValueError('different final coverage')
    print('Direct exclusions', tried, 'pruned', len(groups)-2-tried)
    return final


def events(found, rows):
    kept = g.survivors(w.SETS, found, rows, w.WATCH)
    if ([len(found[i]) for i in w.WATCH] != [1, 11, 8, 53, 25, 5, 42, 21, 6]
            or set(kept) != {(ids, 748, found[748][3]) for ids in w.SETS}):
        raise ValueError('changed first challenges')
    return kept


def obligations(choices, data, leader, found, rows):
    kept = events(found, rows)
    owner, rivals = k.e.s.n.m.challengers(choices, data, endpoints=k.ends, indices=(904,))
    if owner != leader or len(rivals[904]) != 58:
        raise ValueError('different replacement')
    return list(g.obligations(kept, dict.fromkeys(kept, 904), rivals, w.WATCH))


def prepare(root, truth, choices, views):
    data, paths, cuts, solve = b.prepare(root, truth, choices, views)
    final = classify(data, truth, paths, cuts, solve)
    scan = g.probe(truth, choices, data, w.SETS, w.WATCH, endpoints=k.ends)
    leader, found = next(scan)
    rows = list(scan)
    keys = obligations(choices, data, leader, found, rows)
    g.verify_joint(keys, list(g.joint(truth, choices, data, leader, keys, endpoints=k.ends)))
    print('First checks', len(rows), 'replacement checks', len(keys))
    return data, paths, final, solve, leader, rows


def report(root, truth, choices, views):
    prepare(root, truth, choices, views)


if __name__ == '__main__':
    with TemporaryDirectory() as tmp:
        k.e.s.d.reproduce(Path(tmp), report)
