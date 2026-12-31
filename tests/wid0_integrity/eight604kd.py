# SPDX-License-Identifier: GPL-3.0-or-later
"""Check release-30 eight-vote regions using unconditional substitute paths."""
from collections import Counter
from itertools import combinations
from pathlib import Path
from tempfile import TemporaryDirectory

import nine604kc as c

b, g, w, k = c.b, c.g, c.w, c.k
TARGETS = w.WATCH[:8]


def rank_all(truth, leader, data, ids, weights, vote, rank):
    soft = [k.q.cube.combine(*k.ends(data, i), weights) for i in range(1536)]
    rows = k.e.s.d.c.vote.winners(vote, soft)
    votes, _, _ = k.e.s.d.c.vote.tally(rows)
    if (tuple(i for i, (v, _) in enumerate(rows) if v == truth) != ids
            or k.e.s.d.certify(rank, {i: {v: soft[i]} for i, (v, _) in enumerate(rows)}) != 1536):
        raise ValueError('unverified eight-vote tally')
    return votes[truth], votes[leader], max(votes.values())


def classify(truth, data, paths, cuts, solve, score):
    groups = sorted(a for a in b.survivors(paths, cuts, 8) if len(a) == 8)
    inherited = {v for old in w.SETS for v in combinations(old, 8)}
    if len(groups) != 142 or len(inherited) != 18 or not inherited <= set(groups):
        raise ValueError('wrong start')
    extra, accepted, scores = [], set(inherited), []
    direct = 0
    for ids in groups:
        if ids in inherited or any(set(u) <= set(ids) for u in extra):
            continue
        tag, z = solve(ids)
        if tag == 'excluded':
            extra.extend(b.reduce_proof(data, truth, ids, z))
            direct += 1
        elif tag == 'witness':
            scores.append(score(ids, z))
            accepted.add(ids)
        else:
            raise ValueError('unresolved comparison')
    final = cuts+extra
    remain = set(b.survivors(paths, final, 8))
    if (direct != 43 or len(accepted) != 26 or remain != accepted | set(w.SETS)
            or len(scores) != 8 or any(n != 8 or rival <= 8 for n, _, rival in scores)):
        raise ValueError('different census or tally')
    print('Direct', direct, 'feasible', len(accepted), 'scores', scores)
    return sorted(accepted), final


def threatened(sets, found, rows):
    kept = g.survivors(sets, found, rows, TARGETS)
    losses = Counter((sets.index(a), i) for a, i, v in kept)
    if (sets != sorted(set(sets)) or len(sets) != 26
            or [len(found[i]) for i in TARGETS] != [1, 11, 8, 53, 25, 5, 42, 21]
            or losses != {(11, 819): 4, (12, 819): 7, (15, 1448): 1}):
        raise ValueError('different threats')
    # Several challengers can take one vote. No affected set threatens two paths.
    return sorted({a for a, _, _ in kept})


def vulnerable(groups, j, found, rows):
    if (not groups or len(set(groups)) != len(groups) or j in TARGETS or any(j in a for a in groups)
            or set(found) != {j} or not found[j] or len(found[j]) != len(set(found[j]))):
        raise ValueError('invalid substitute')
    keys = {(a, j, v) for a in groups for v in found[j]}
    if (len(rows) != len(keys) or {key for key, _, _ in rows} != keys
            or any(t not in ('witness', 'excluded', 'reused') for _, t, _ in rows)):
        raise ValueError('missing or unresolved substitute check')
    return sorted({a for (a, _, _), tag, _ in rows if tag == 'witness'})


def prepare(root, truth, choices, views):
    data, paths, cuts, solve, leader, previous = c.prepare(root, truth, choices, views)
    sets, final = classify(truth, data, paths, cuts, solve, lambda ids, z: rank_all(
        truth, leader, data, ids, z, root/'vote', root/'rank'))
    scan = g.probe(truth, choices, data, sets, TARGETS, endpoints=k.ends, previous=previous)
    owner, found = next(scan)
    if owner != leader:
        raise ValueError('changed leader')
    rows = list(scan)
    groups = threatened(sets, found, rows)
    for j, count, left in [(748, 18, [sets[15]]), (1052, 47, [])]:
        scan = g.probe(truth, choices, data, groups, (j,), endpoints=k.ends)
        owner, alternatives = next(scan)
        checks = list(scan)
        if owner != leader or len(checks) != count or vulnerable(groups, j, alternatives, checks) != left:
            raise ValueError('replacement not secured')
        groups = left
    print('First checks', len(rows), 'substitute checks', 18+47)
    return data, paths, final, solve, leader, rows, sets


def report(root, truth, choices, views):
    prepare(root, truth, choices, views)


if __name__ == '__main__':
    with TemporaryDirectory() as tmp:
        k.e.s.d.reproduce(Path(tmp), report)
