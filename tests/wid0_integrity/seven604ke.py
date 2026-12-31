# SPDX-License-Identifier: GPL-3.0-or-later
"""Classify release-30 sevens and count distinct protected votes for one rival."""
from collections import Counter
from itertools import combinations
from pathlib import Path
from tempfile import TemporaryDirectory

import eight604kd as d

b, g, k = d.b, d.g, d.k
TARGETS = (366, 1500, 748, 279, 288, 1448, 845)
SPARES = (280, 1052, 819)


def classify(data, truth, paths, cuts, eights, solve, score):
    sets = sorted(a for a in b.survivors(paths, cuts, 7) if len(a) == 7)
    inherited = {a for old in eights for a in combinations(old, 7)}
    if len(sets) != 229 or len(inherited) != 124 or not inherited <= set(sets):
        raise ValueError('different starting census')
    extra, scores, direct = [], {}, 0
    for ids in sets:
        if ids in inherited or any(set(x) <= set(ids) for x in extra):
            continue
        tag, proof = solve(ids)
        if tag == 'excluded':
            extra.extend(b.reduce_proof(data, truth, ids, proof))
            direct += 1
        elif tag == 'witness':
            scores[ids] = score(ids, proof)
        else:
            raise ValueError('unresolved seven')
    final = cuts+extra
    left = list(b.survivors(paths, final, 6))
    accepted = inherited | set(scores)
    if (direct != 51 or len(scores) != 6 or len(extra) != 52
            or Counter(map(len, left)) != {6: 460, 7: 130, 8: 26, 9: 2}
            or accepted != {a for a in left if len(a) == 7}
            or len({six for ids in accepted for six in combinations(ids, 6)}) != 348
            or set(eights) != {a for a in left if len(a) == 8}
            or set(d.w.SETS) != {a for a in left if len(a) == 9}
            or any(n != 7 or not 7 < old <= high for n, old, high in scores.values())):
        raise ValueError('different census or scores')
    print('Direct', direct, 'feasible', len(accepted), 'scores', list(scores.values()))
    return sorted(accepted), final


def missing(events):
    # Several alternatives can displace only one vote on the same path.
    return Counter(a for a, _ in {(a, i) for a, i, v in events})


def replace(need, used, j, rivals, rows):
    if (not need or any(n <= 0 for n in need.values()) or j in used
            or any(j in a for a in need) or not rivals or len(set(rivals)) != len(rivals)):
        raise ValueError('invalid spare')
    keys = {(a, j, v) for a in need for v in rivals}
    if (len(rows) != len(keys) or {key for key, _, _ in rows} != keys
            or any(tag not in ('witness', 'reused', 'excluded') for _, tag, _ in rows)):
        raise ValueError('incomplete spare coverage')
    exposed = {a for (a, _, _), tag, _ in rows if tag == 'witness'}
    return need - Counter(a for a in need if a not in exposed)


def cover(sets, found, rows, check):
    events = g.survivors(sets, found, rows, TARGETS)
    need = missing(events)
    if (len(sets) != 130 or len(set(sets)) != len(sets)
            or [len(found[i]) for i in TARGETS] != [1, 5, 6, 8, 11, 21, 25]
            or Counter(i for _, i, _ in events) != {748: 132, 1448: 10}
            or Counter(need.values()) != {1: 103, 2: 10}):
        raise ValueError('unexpected first challenges')
    used = set(TARGETS)
    for j, count, remaining in zip(SPARES, [42, 47, 53], [{1: 7, 2: 3}, {1: 3}, {}], strict=True):
        rivals, tests = check(sorted(need), j)
        need = replace(need, used, j, rivals, tests)
        used.add(j)
        if len(rivals) != count or Counter(need.values()) != remaining:
            raise ValueError('different spare result')
        print('Spare', j, len(tests), 'checks, remaining', len(need))
    if need:
        raise ValueError('unprotected regions')


def ties(data, leader, paths):
    """Include score equality at the independent extreme and check the paired margin."""
    ref = k.q.cube.signs([leader])[0]
    counts = {}
    for i in paths:
        a, z = k.ends(data, i)
        worst = [-s for s in k.q.cube.favorable(leader, [-v for v in a], [-v for v in z])]
        score = sum(int(s)*x for s, x in zip(ref, worst, strict=True))
        hits, done = k.q.f.e.above(worst, score-1)
        if not done or [v for _, v in hits].count(leader) != 1:
            raise ValueError('incomplete tie search')
        margins = [k.q.cube.lower(a, z, ref-k.q.cube.signs([v])[0])
                   for _, v in hits if v != leader]
        counts[i] = sum(v < 0 for v in margins), margins.count(0)
    return counts


def verify_margins(counts):
    expected = dict(zip(TARGETS+SPARES, (1, 5, 6, 8, 11, 21, 25, 42, 47, 53), strict=True))
    if counts != {i: (n, 0) for i, n in expected.items()}:
        raise ValueError('changed strict count or zero-margin alternative')


def prepare(root, truth, choices, views):
    data, paths, cuts, solve, leader, previous, eights = d.prepare(root, truth, choices, views)
    sets, final = classify(data, truth, paths, cuts, eights, solve, lambda ids, x: d.rank_all(
        truth, leader, data, ids, x, root/'vote', root/'rank'))

    def scan(groups, targets):
        jobs = g.probe(truth, choices, data, groups, targets, endpoints=k.ends, previous=previous)
        who, rivals = next(jobs)
        if who != leader:
            raise ValueError('different rival')
        return rivals, list(jobs)

    def check(groups, j):
        rivals, tested = scan(groups, (j,))
        return rivals[j], tested

    found, rows = scan(sets, TARGETS)
    cover(sets, found, rows, check)
    verify_margins(ties(data, leader, TARGETS+SPARES))
    return data, paths, final, solve, leader, rows, sets


def report(root, truth, choices, views):
    prepare(root, truth, choices, views)


if __name__ == '__main__':
    with TemporaryDirectory() as tmp:
        k.e.s.d.reproduce(Path(tmp), report)
