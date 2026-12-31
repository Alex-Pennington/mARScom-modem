# SPDX-License-Identifier: GPL-3.0-or-later
"""Release 31. Count eight-vote groups and protect a rival under simultaneous losses."""
from collections import Counter
from itertools import combinations
from pathlib import Path
from tempfile import TemporaryDirectory

import rival604kj as j
import six604kf as six

b, g, h = j.ceiling.b, j.g, j.h
TARGETS = j.WATCH[:8]


def partition(data, truth, groups, inherited, solve, score, *, endpoints=h.ends):
    """Skip inherited witnesses and supersets of already verified exclusions."""
    extra, scores, direct = [], {}, 0
    for a in groups:
        if a in inherited or any(set(c) <= set(a) for c in extra):
            continue
        tag, z = solve(a)
        if tag == 'excluded':
            extra.extend(b.reduce_proof(data, truth, a, z, endpoints=endpoints))
            direct += 1
        elif tag == 'witness':
            scores[a] = score(a, z)
        else:
            raise ValueError('unresolved group')
    return extra, scores, direct


def classify(data, truth, cuts, solve, score):
    paths = h.k.PATHS
    groups = sorted(a for a in b.survivors(paths, cuts, 8) if len(a) == 8)
    inherited = {a for old in j.NINES for a in combinations(old, 8)}
    if len(groups) != 120 or len(inherited) != 18 or not inherited <= set(groups):
        raise ValueError('different initial coverage')
    extra, scores, direct = partition(data, truth, groups, inherited, solve, score)
    final = cuts + extra
    sets = sorted(inherited | set(scores))
    remaining = list(b.survivors(paths, final, 7))
    if (direct != 40 or len(extra) != 45 or len(scores) != 8
            or Counter(map(len, remaining)) != {7: 215, 8: 26, 9: 2}
            or {a for a in remaining if len(a) >= 8} != set(sets) | set(j.NINES)
            or any(n != 8 or not 8 < first <= high for n, first, high, _ in scores.values())):
        raise ValueError('different eight-vote census or control')
    print('Direct', direct, 'extra supports', len(extra), 'sets', len(sets),
          'controls', [(sets.index(a), s[:3]) for a, s in scores.items()])
    return sets, final


def initial(groups, rivals, rows, targets=TARGETS):
    """Count possible lost votes, merging challengers only on the same path."""
    if any(len(group) != len(targets) for group in groups):
        raise ValueError('wrong tally')
    g.survivors(groups, rivals, rows, targets)
    history = [(key, 'unprotected' if tag == 'witness' else tag, proof)
               for key, tag, proof in rows]
    return six.losses(groups, targets, rivals, history), history


def supplement(need, history, spares, check):
    """Try uncredited paths only in the regions still short of votes."""
    used = {i for (_, i, _), _, _ in history}
    stages = []
    for path in spares:
        if not need:
            break
        if path in used:
            raise ValueError('duplicate spare')
        rivals, rows = check(sorted(need), path)
        need = six.reduce_need(need, used, (path,), rivals, rows)
        used.add(path)
        history.extend(rows)
        stages.append((path, len(rows), len(need), sum(need.values())))
    return need, stages


def control(sets, found, history, joint, score):
    """Can two observed displacements in the same region actually coincide?"""
    a = sets[15]
    key = a, 748, found[748][5], 1448, found[1448][24]
    risks = {item for item, tag, _ in history if tag == 'unprotected'}
    if (a, *key[1:3]) not in risks or (a, *key[3:]) not in risks:
        raise ValueError('missing control threat')
    checks = joint([key])
    if len(checks) != 1 or checks[0][:2] != (key, 'witness'):
        raise ValueError('missing simultaneous displacement')
    n, original, high, lost = score(a, checks[0][2])
    if n != 8 or not 8 <= original <= high or not {748, 1448} <= set(lost):
        raise ValueError('unexpected joint ranking')
    print('Concurrent control', n, original, high, lost)


def primary(sets, found, rows):
    need, history = initial(sets, found, rows)
    expected = {(a, 748, found[748][5]) for i, a in enumerate(sets) if i not in (11, 12)}
    expected.update((sets[i], 748, found[748][4]) for i in (6, 8))
    expected.add((sets[15], 1448, found[1448][24]))
    if (len(rows) != 5668 or tuple(len(found[p]) for p in TARGETS) != j.COUNTS[:8]
            or {key for key, t, _ in history if t == 'unprotected'} != expected
            or len(need) != 24 or sum(need.values()) != 25 or need[sets[15]] != 2):
        raise ValueError('changed risk set')
    return need, history


def prepare(root, truth, choices, views):
    data, cuts, solve, leader, nine = j.prepare(root, truth, choices, views)

    def score(a, z):
        return j.rank_all(truth, leader, data, a, z, root/'vote', root/'rank')

    sets, final = classify(data, truth, cuts, solve, score)
    scan = g.probe(truth, choices, data, sets, TARGETS, endpoints=h.ends, previous=nine)
    owner, found = next(scan)
    if owner != leader:
        raise ValueError('different original leader')
    need, history = primary(sets, found, list(scan))
    control(sets, found, history,
            lambda keys: list(g.joint(truth, choices, data, leader, keys, endpoints=h.ends)),
            score)

    def check(groups, path):
        stream = six.certificates(data, truth, choices, leader, groups, (path,),
                                  nine + history, endpoints=h.ends)
        return next(stream), list(stream)

    left, stages = supplement(need, history, (819, 1052), check)
    if left or stages != [(819, 4632, 1, 1), (1052, 235, 0, 0)]:
        raise ValueError('unprotected eight or different replacement coverage')
    print('Spare paths, checks, remaining sets and deficits', stages)
    return data, final, solve, leader, nine + history, sets


def report(root, truth, choices, views):
    prepare(root, truth, choices, views)


if __name__ == '__main__':
    with TemporaryDirectory() as tmp:
        h.s.d.reproduce(Path(tmp), report)
