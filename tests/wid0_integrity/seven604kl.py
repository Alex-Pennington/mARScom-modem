# SPDX-License-Identifier: GPL-3.0-or-later
"""Check the release-31 seven-vote regions with integer exclusions."""
from collections import Counter
from itertools import combinations
from math import comb
from pathlib import Path
from tempfile import TemporaryDirectory

import eight604kk as e

b, g, h, six = e.b, e.g, e.h, e.six
TARGETS = e.TARGETS[:7]
SPARES = (280, 819, 1052, 904)


def classify(data, truth, cuts, eights, solve, score):
    paths = h.k.PATHS
    groups = sorted(a for a in b.survivors(paths, cuts, 7) if len(a) == 7)
    inherited = {a for old in eights for a in combinations(old, 7)}
    if (len(groups) != 215 or len(inherited) != 124 or not inherited <= set(groups)
            or len(eights) != 26 or len(set(eights)) != 26):
        raise ValueError('different initial sets')
    extra, scores, direct = e.partition(data, truth, groups, inherited, solve, score)
    final = cuts + extra
    sets = sorted(inherited | set(scores))
    remaining = list(b.survivors(paths, final, 6))
    if (direct != 48 or len(extra) != 50 or len(scores) != 6
            or Counter(map(len, remaining)) != {6: 446, 7: 130, 8: 26, 9: 2}
            or {a for a in remaining if len(a) >= 7} != set(sets) | set(eights) | set(e.j.NINES)
            or any(n != 7 or not 7 < first <= high for n, first, high, _ in scores.values())):
        raise ValueError('different seven-vote census or ranking')
    print('Direct', direct, 'conflicts', len(extra), 'sets', len(sets),
          'controls', [(sets.index(a), s[:3]) for a, s in scores.items()])
    return sets, final


def screen(data, truth, choices, leader, previous):
    """Older records supply proof terms only. Check every one on the current domain."""
    counts = dict(zip(h.WATCH, h.COUNTS, strict=True))

    def check(groups, paths):
        scan = six.certificates(data, truth, choices, leader, groups, paths, previous,
                                endpoints=h.ends)
        found = next(scan)
        if any(len(found[i]) != counts[i] for i in paths):
            raise ValueError('changed challenger list')
        return found, list(scan)
    return check


def check_double_loss(eight, groups, earlier, history, plan, *, size=7):
    """The eight-vote control is feasible in every projected group."""
    pair = {748, 1448}
    known = {(j, v) for (a, j, v), tag, _ in earlier
             if a == eight and j in pair and tag == 'unprotected'}
    if len(known) != 2 or {j for j, _ in known} != pair:
        raise ValueError('missing double-loss control')
    if size not in (6, 7) or len(eight) != 8 or tuple(sorted(set(eight))) != eight:
        raise ValueError('invalid control or projection')
    subsets = set(combinations(eight, size))
    if len(subsets) != comb(8, size) or not subsets <= set(groups):
        raise ValueError('missing projected subset')
    open_keys = {key for key, tag, _ in history if tag == 'unprotected'}
    for a in subsets:
        if any((a, j, v) not in open_keys for j, v in known):
            raise ValueError('observed displacement was excluded')
        if any(set(paths) == pair for paths in plan.get(a, ())):
            raise ValueError('contradicts simultaneous displacement')
    return sorted(groups.index(a) for a in subsets)


def settle(sets, check, joint, *, control):
    need, history, stages = six.protect(sets, TARGETS, SPARES, check)
    if stages != [
        (TARGETS, 130, 17550, {1: 103, 2: 14}),
        ((280,), 117, 9711, {1: 13, 2: 4}),
        ((819,), 17, 3281, {1: 7, 2: 1}),
        ((1052,), 8, 1880, {1: 3, 2: 1}),
        ((904,), 4, 1132, {1: 3, 2: 1}),
    ]:
        raise ValueError('different first-stage coverage')
    plan = {sets[i]: pairs for i, pairs in {
        48: [(1448, 280)], 50: [(1448, 1052)], 101: [(748, 280)],
        102: [(748, 1448), (280, 1052)],
    }.items()}
    eight, previous = control
    indices = check_double_loss(eight, sets, previous, history, plan)
    if len(set(sets[102]) - set(eight)) != 4:
        raise ValueError('changed group 102 overlap')
    print('Eight-vote group 15 projects to', indices)
    keys = six.joint_keys(need, history, plan)
    if len(keys) != 10:
        raise ValueError('different simultaneous conditions')
    g.verify_joint(keys, joint(keys))
    print('Stages', stages, 'joint exclusions', len(keys))
    return history


def prepare(root, truth, choices, views):
    data, cuts, solve, leader, previous, eights = e.prepare(root, truth, choices, views)

    def score(a, z):
        return e.j.rank_all(truth, leader, data, a, z, root/'vote', root/'rank')

    sets, final = classify(data, truth, cuts, eights, solve, score)
    history = settle(sets, screen(data, truth, choices, leader, previous),
                     lambda keys: list(g.joint(truth, choices, data, leader, keys, endpoints=h.ends)),
                     control=(eights[15], previous))
    return data, final, solve, leader, previous + history, sets


def report(root, truth, choices, views):
    prepare(root, truth, choices, views)


if __name__ == '__main__':
    with TemporaryDirectory() as tmp:
        h.s.d.reproduce(Path(tmp), report)
