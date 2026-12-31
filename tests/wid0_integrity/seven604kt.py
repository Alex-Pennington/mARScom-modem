# SPDX-License-Identifier: GPL-3.0-or-later
"""Release 32. Check which seven-path conditions still protect path 1448."""
from collections import Counter
from itertools import combinations
from pathlib import Path
from tempfile import TemporaryDirectory

import eight604ks as eight

r, p, b, g = eight.r, eight.p, eight.b, eight.g
PARENT = (125, 253, 407, 547, 644, 873, 974, 1315)


def projections(eights, groups):
    # Group 15 has a fully ranked simultaneous 748 / 1448 loss at zero.
    # Its positive example satisfies each subset. An exclusion need not.
    if len(eights) != 26 or eights[15] != PARENT:
        raise ValueError('different double-loss parent')
    children = sorted(combinations(PARENT, 7))
    if any(groups.count(a) != 1 for a in children):
        raise ValueError('missing or repeated seven-path projection')
    return children


def omitted(ids):
    if tuple(sorted(set(ids))) != ids or len(ids) != 7 or not set(ids) < set(PARENT):
        raise ValueError('not a projection')
    return next(iter(set(PARENT) - set(ids)))


def classify(data, truth, cuts, eights, solve, score):
    before = list(b.survivors(p.k.PATHS, cuts, 7))
    groups = sorted(a for a in before if len(a) == 7)
    inherited = {x for a in eights for x in combinations(a, 7)}
    if (len(groups) != 218 or len(inherited) != 124 or not inherited <= set(groups)
            or set(eights) != {a for a in before if len(a) == 8}):
        raise ValueError('different seven-path candidates')
    extra, scores, direct = eight.old.partition(data, truth, groups, inherited, solve, score,
                                               endpoints=p.ends)
    final = cuts + extra
    sets = sorted(inherited | set(scores))
    left = list(b.survivors(p.k.PATHS, final, 6))
    expected = {7: 130, 8: 26, 9: 2}
    if (direct != 49 or len(extra) != 51 or len(scores) != 6
            or Counter(map(len, left)) != {6: 444, **expected}
            or {a for a in left if len(a) >= 7} != set(sets) | set(eights) | set(r.NINES)
            or any(eight.km.membership(a for a in left if len(a) == n) != digest
                   for n, digest in eight.km.UPPER.items())
            or any(n != 7 or not 7 <= first <= high for n, first, high, _ in scores.values())
            or sets[101] not in scores or set(scores[sets[101]][3]) != {819, 1052}):
        raise ValueError('different membership, rank or simultaneous reserve loss')
    print('Direct', direct, 'supports', len(extra), 'groups', len(sets),
          'controls', [(sets.index(a), result) for a, result in scores.items()])
    return sets, final


def verify(children, rivals, rows):
    words = rivals.get(1448, ())
    if (len(children) != 8 or {omitted(a) for a in children} != set(PARENT)
            or set(rivals) != {1448} or len(words) != 96 or len(set(words)) != 96):
        raise ValueError('different projections or challenge list')
    g.verify_joint([(a, 1448, v) for a in children for v in words], rows)
    supports = {v: set() for v in words}
    for (a, i, v), _, proof in rows:
        used = frozenset(path for _, path, _, _ in proof if path != i)
        if not used or not used <= set(a):
            raise ValueError('invalid projection support')
        supports[v].add(used)
    # Count purely by containment. Lack of a matching proof is inconclusive.
    gaps = [(a, v) for a in combinations(PARENT, 6) for v, terms in supports.items()
            if not any(used.issubset(a) for used in terms)]
    print('Projected checks', Counter(t for _, t, _ in rows),
          'minimum support sizes', Counter(min(map(len, s)) for s in supports.values()),
          'uncovered six-path conditions', len(gaps), 'groups', len({a for a, v in gaps}))
    return gaps


def prepare(root, truth, choices, views, *, projection_check=None):
    data, cuts, solve, leader, previous, eights = eight.prepare(root, truth, choices, views)

    def score(a, z):
        return r.j.rank_all(truth, leader, data, a, z, root/'vote', root/'rank', endpoints=p.ends)

    groups, final = classify(data, truth, cuts, eights, solve, score)
    children = projections(eights, groups)
    ends = r.band(1, 4, 4)
    scan = g.probe(truth, choices, data, children, (1448,), endpoints=ends)
    owner, rivals = next(scan)
    if owner != leader:
        raise ValueError('different leader')
    rows = list(scan)
    gaps = verify(children, rivals, rows)
    if projection_check is not None:
        projection_check(rivals[1448], rows, gaps)
    # Restricted proofs cannot enter the unrestricted seven-vote census.
    return data, final, solve, leader, previous, groups


def report(root, truth, choices, views):
    prepare(root, truth, choices, views)


if __name__ == '__main__':
    with TemporaryDirectory() as tmp:
        p.s.d.reproduce(Path(tmp), report)
