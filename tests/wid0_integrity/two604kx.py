# SPDX-License-Identifier: GPL-3.0-or-later
"""Release 32. Check two-vote regions and simultaneous losses on 366 and 1500."""
from collections import Counter, defaultdict
from itertools import product
from pathlib import Path
from tempfile import TemporaryDirectory

import floor604kw as w

v, p, j, g, six = w.v, w.p, w.j, w.g, w.u.six
FIRST, SPARES = (366, 1500), (279, 288, 845, 748)
COUNTS = {2: 185, 3: 534, 4: 772, 5: 649, 6: 358, 7: 130, 8: 26, 9: 2}


def census(cuts):
    left = list(v.k.b.survivors(p.k.PATHS, cuts, 2))
    if len(set(left)) != len(left) or Counter(map(len, left)) != COUNTS:
        raise ValueError('changed upper sets')
    return {n: sorted(a for a in left if len(a) == n) for n in range(2, 6)}


def assignments(groups):
    plan = {groups[n]: [(366, 845)] for n in (111, 113, 116, 178)}
    plan[groups[116]].append((279, 288))
    plan[groups[38]] = [(279, 1500)]
    return plan


def simultaneous(groups, history):
    risks = defaultdict(list)
    for (a, i, word), tag, _ in history:
        if i in FIRST and tag == 'unprotected':
            risks[a, i].append(word)
    return [(a, 366, x, 1500, y) for a in groups
            for x, y in product(risks[a, 366], risks[a, 1500])]


def settle(groups, check, joint):
    if groups != sorted(groups) or len(groups) != 185:
        raise ValueError('different order or pair count')
    need, history, stages = six.protect(groups, FIRST, SPARES, check)
    if stages != [
        (FIRST, 185, 2960, {1: 43, 2: 9}),
        ((279,), 52, 1768, {1: 9, 2: 1}),
        ((288,), 10, 320, {1: 4, 2: 1}),
        ((845,), 5, 415, {1: 4, 2: 1}),
        ((748,), 5, 50, {1: 4, 2: 1}),
    ]:
        raise ValueError('different backup coverage')
    keys = six.joint_keys(need, history, assignments(groups))
    if Counter(groups.index(key[0]) for key in keys) != {38: 6, 111: 1, 113: 1, 116: 3, 178: 1}:
        raise ValueError('different joint coverage')
    g.verify_joint(keys, joint(keys))
    print('Two votes', stages, Counter(t for _, t, _ in history), 'joint', len(keys))
    return history


def identity(before, after):
    if (len(before[366]) != 1 or len(before[1500]) != 5
            or len(after[366]) != 3 or len(after[1500]) != 13
            or after[366][2] != before[366][0]
            or after[1500][5:7] != before[1500][2:4]):
        raise ValueError('different challenge identity')


def reset(a, z, key, rank, returns):
    """Check the full winners and the two specific margins separately."""
    if len(z) != 40:
        raise ValueError('incomplete blend')
    (actual, first, high, lost), margins = rank(key, z)
    if (actual != a or not set(FIRST) <= set(lost) or margins != (True, True)
            or not len(a) <= first <= high):
        raise ValueError('wrong displacement')
    if a == (547, 1049, 1315) and set(lost) != {366, 1500, 748, 1448, 819}:
        raise ValueError('different group 178 losses')
    if not z[24]:
        if returns:
            raise ValueError('unchanged weight cannot restore a vote')
        return first, high, None
    raw = list(z)
    raw[24] = 0
    (ids, original, top, missing), signs = rank(key, raw)
    if (ids != actual or 366 not in missing or (1500 not in missing) != returns
            or signs != (True, not returns) or not len(a) <= original <= top):
        raise ValueError('changed reset control')
    return first, high, (original, top)


def audit(groups, words, keys, rows, rank):
    if (len(keys) != 41 or len(set(keys)) != len(keys)
            or len({a for a, *_ in keys}) != 9 or len(rows) != len(keys)
            or {k for k, _, _ in rows} != set(keys)):
        raise ValueError('different simultaneous coverage')
    controls = {}
    for key, tag, z in rows:
        if tag in ('excluded', 'reused'):
            continue  # g.joint replays each proof on this exact key
        a, i, x, other, y = key
        if tag != 'witness' or (i, other) != FIRST or x != words[366][2]:
            raise ValueError('unresolved combination')
        n, ix = groups.index(a), words[1500].index(y)
        if (ix == 5) != (z[24] == 0):
            raise ValueError('different zero-weight cases')
        actual = (547, 1049, 1315) if n == 178 else a
        if not set(a) <= set(actual):
            raise ValueError('missing named path')
        controls[n, ix] = reset(actual, z, key, rank, ix == 6 and n != 113)
    if set(controls) != {(111, 6)} | set(product((113, 116, 178), (5, 6))):
        raise ValueError('different ranked controls')
    print('Both lost', Counter(t for _, t, _ in rows), controls)


def prepare(root, truth, choices, views):
    data, cuts, solve, leader, previous, _ = w.prepare(root, truth, choices, views)
    levels = census(cuts)
    groups = levels[2]
    prior = p.h.release(p.k.release(p.k.e.add23(next(p.s.masks(views))[1])))
    old, before = p.s.n.m.challengers(choices, prior, endpoints=p.h.ends, indices=FIRST)
    owner, words = p.s.n.m.challengers(choices, data, endpoints=p.ends, indices=FIRST)
    if owner != leader or old != leader:
        raise ValueError('different leader')
    identity(before, words)

    def joint(keys):
        return list(g.joint(truth, choices, data, leader, keys, endpoints=p.ends))

    def rank(key, z):
        actual = j.rank_paths(truth, leader, data, z, root/'vote', root/'rank',
                              watched=j.WATCH+(1052, 904), endpoints=p.ends)
        _, i, x, other, y = key
        margins = tuple(v.margin(word, leader, p.q.cube.combine(*p.ends(data, path), z)) > 0
                        for path, word in ((i, x), (other, y)))
        return actual, margins

    check = w.u.check_factory(data, truth, choices, leader, previous)
    history = settle(groups, check, joint)
    keys = simultaneous(groups, history)
    audit(groups, words, keys, joint(keys), rank)
    return data, cuts, solve, leader, previous + history, levels


def report(root, truth, choices, views):
    prepare(root, truth, choices, views)


if __name__ == '__main__':
    with TemporaryDirectory() as tmp:
        p.s.d.reproduce(Path(tmp), report)
