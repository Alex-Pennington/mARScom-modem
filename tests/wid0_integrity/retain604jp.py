# SPDX-License-Identifier: GPL-3.0-or-later
"""Test necessary leader losses on the seven six-vote regions from 604jo."""
from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory

import sensitivity604jo as s

q = s.q
TARGETS = (*s.WATCH, 288, 819)


def conditions(truth, choices, data, sets):
    leader, found = s.n.m.challengers(choices, data, endpoints=s.ends, indices=TARGETS)
    union = sorted(set().union(*sets))
    if (len(sets) != 7 or len(set(sets)) != 7 or any(len(set(ids)) != 6 for ids in sets)
            or set(union) & set(TARGETS) or leader == truth):
        raise ValueError('incorrect maximum sets or leader')
    pool = sorted(set().union(*(v.keys() for v in choices.values()))-{truth})
    correct = {i: q.build(data, i, truth, pool, s.ends) for i in union}
    yield leader, found
    for i in TARGETS:
        for v in found[i]:
            extra = q.build(data, i, v, [leader], s.ends)
            for ids in sorted(sets):
                tag, proof = q.strict(data, [correct[j] for j in ids]+[extra], truth, ids,
                                      endpoints=s.ends)
                if tag == 'excluded':
                    q.confirm(data, truth, ids, v, leader, proof, s.ends, i)
                yield (ids, i, v), tag, proof


def survivors(sets, found, rows):
    if ({i: len(set(words)) for i, words in found.items()} != dict(zip(TARGETS, [4, 5, 5, 1, 3, 4]))
            or any(len(v) != len(set(v)) for v in found.values())):
        raise ValueError('different challenger lists')
    expected = {(ids, i, v) for ids in sets for i, group in found.items() for v in group}
    if len(expected) != 154 or len(rows) != len(expected) or {key for key, _, _ in rows} != expected:
        raise ValueError('incomplete branch coverage')
    kept = []
    for key, tag, _ in rows:
        if tag == 'witness':
            kept.append(key)
        elif tag != 'excluded':
            raise ValueError('unresolved condition')
    if Counter(i for ids, i, _ in kept) != {280: 6, 1500: 1}:
        raise ValueError('unexpected residual paths')
    return kept


def intersections(kept, replacements):
    if len(set(replacements)) != 4 or len(replacements) != 4:
        raise ValueError('missing alternative on 845')
    for ids, i, v in kept:
        for group, j, w in kept:
            if ids == group and i < j:
                yield ids, i, v, j, w
        for w in replacements:
            yield ids, i, v, 845, w


def joint(truth, choices, data, leader, kept):
    owner, found = s.n.m.challengers(choices, data, endpoints=s.ends, indices=(845,))
    if owner != leader or any(845 in ids for ids, _, _ in kept):
        raise ValueError('invalid replacement path')
    pool = sorted(set().union(*(v.keys() for v in choices.values()))-{truth})
    correct = {i: q.build(data, i, truth, pool, s.ends) for i in set().union(*(k[0] for k in kept))}
    for key in intersections(kept, found[845]):
        ids, i, v, j, w = key
        more = [q.build(data, path, other, [leader], s.ends) for path, other in [(i, v), (j, w)]]
        tag, proof = q.strict(data, [correct[a] for a in ids]+more, truth, ids, endpoints=s.ends)
        if tag != 'excluded':
            raise ValueError('joint defeat possible or unresolved')
        q.confirm(data, truth, ids, v, leader, proof, s.ends, i, extra=(j, w))
        yield key


def verify(kept, replacements, keys):
    expected = set(intersections(kept, replacements))
    if set(keys) != expected or len(keys) != 29 or len(expected) != 29:
        raise ValueError('missing or duplicate intersection')
    return Counter(j for ids, i, v, j, w in keys)


def report(root, truth, choices, views):
    k, data, _, paths, _, _ = next(s.screen(truth, choices, views,
                                             lambda k, x: s.d.c.vote.winners(root/'vote', x)))
    if k != 36:
        raise ValueError('wrong digit')
    levels, tests, witnesses = s.common(truth, choices, data, paths)
    s.verify_front(levels, tests, witnesses)
    sets = sorted(levels[6])
    scan = conditions(truth, choices, data, sets)
    leader, found = next(scan)
    kept = survivors(sets, found, list(scan))
    keys = list(joint(truth, choices, data, leader, kept))
    replacements = sorted({w for ids, i, v, j, w in keys if j == 845})
    print('Six votes', len(sets), 'retained by rival', verify(kept, replacements, keys))


if __name__ == '__main__':
    with TemporaryDirectory() as tmp:
        s.d.reproduce(Path(tmp), report)
