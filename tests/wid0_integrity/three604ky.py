# SPDX-License-Identifier: GPL-3.0-or-later
"""Check distinct wrong votes in the release-32 three-path regions."""
from collections import Counter, defaultdict
from pathlib import Path
from tempfile import TemporaryDirectory

import two604kx as x

p, g, j, six = x.p, x.g, x.j, x.six
FIRST = (366, 1500, 279)
SPARES = (288, 845, 748, 1448, 280)
CONTROL = (547, 1049, 1315)


def preserve(groups, words, records, plan):
    """Keep the two simultaneous losses seen in the 178 controls."""
    if groups[439] != CONTROL:
        raise ValueError('different control group')
    risks = {(i, w) for (a, i, w), tag, _ in records if a == CONTROL and tag == 'unprotected'}
    required = {(366, words[366][2]), (1500, words[1500][5]), (1500, words[1500][6])}
    if not required <= risks:
        raise ValueError('missing simultaneous challenge')
    # The ranked controls also lose 748, 1448 and 819. No two of these
    # five paths can supply a guaranteed vote in this region.
    lost = {366, 1500, 748, 1448, 819}
    tested = {i for (a, i, _), _, _ in records if a == CONTROL}
    if not (lost & tested) <= {i for i, _ in risks}:
        raise ValueError('contradictory individual vote')
    if any(set(pair) <= lost for pair in plan.get(CONTROL, ())):
        raise ValueError('contradictory joint vote')


# For each group, two paths with zero-based challenger indices.
COINCIDENT = {
    73: [
        (1500, 2, 748, 6), (1500, 11, 748, 6), (288, 11, 748, 6),
    ],
    144: [
        (1500, 2, 748, 6),
    ],
    145: [
        (1500, 2, 748, 6),
    ],
    198: [
        (288, 11, 845, 30), (1500, 6, 288, 11), (1500, 6, 845, 30),
        (288, 11, 280, 56), (845, 30, 280, 27), (288, 11, 1448, 35),
        (845, 30, 1448, 35), (1500, 6, 280, 27), (288, 11, 748, 3),
        (845, 30, 748, 2), (1500, 6, 1448, 35), (1448, 35, 280, 27),
        (1500, 6, 748, 2), (748, 2, 280, 27), (748, 2, 1448, 35),
    ],
    201: [
        (288, 11, 845, 30), (288, 11, 1448, 35), (845, 30, 1448, 35),
        (288, 11, 748, 5), (288, 11, 280, 56), (845, 30, 748, 2),
        (845, 30, 280, 27), (1500, 6, 288, 11), (1500, 6, 845, 30),
        (748, 2, 1448, 35), (1448, 35, 280, 27), (1500, 3, 1448, 35),
        (748, 2, 280, 27), (1500, 2, 748, 5), (1500, 6, 280, 27),
    ],
    439: [
        (288, 11, 280, 56), (288, 11, 1448, 35), (1500, 6, 288, 11),
        (1448, 35, 280, 27), (288, 11, 748, 2), (1500, 5, 280, 27),
        (748, 2, 280, 27),
    ],
}


def counterexamples(groups, words, records):
    open_keys = {key for key, tag, _ in records if tag == 'unprotected'}
    keys = []
    for n, cases in COINCIDENT.items():
        a = groups[n]
        for i, ix, j2, iy in cases:
            first, other = words[i][ix], words[j2][iy]
            if i == j2 or not {(a, i, first), (a, j2, other)} <= open_keys:
                raise ValueError('inconsistent control condition')
            keys.append((a, i, first, j2, other))
    if len(keys) != 42 or len(set(keys)) != 42:
        raise ValueError('different control count')
    return keys


def audit(groups, keys, rows, score):
    edges = defaultdict(set)
    for expected, (key, tag, z) in zip(keys, rows, strict=True):
        if expected != key or tag != 'witness':
            raise ValueError('missing pair witness')
        a, i, _, r, _ = key
        (actual, original, high, lost), signs = score(key, z)
        if (not set(a) <= set(actual) or not {i, r} <= set(lost)
                or not len(actual) <= original <= high or signs != (True, True)):
            raise ValueError('different joint displacement')
        edges[groups.index(a)].add(frozenset((i, r)))
        print('Lost together', groups.index(a), i, r, actual, original, high, lost)
    paths = {288, 845, 748, 1448, 280, 1500}
    complete = {frozenset((a, b)) for a in paths for b in paths if a != b}
    if any(edges[n] != complete for n in (198, 201)):
        raise ValueError('incomplete pair coverage')


def first_plan(groups):
    plan = {}
    for pair, numbers in [
        ((366, 845), (416, 418, 434, 437, 439, 494, 526)),
        ((1500, 288), (73, 144, 145)),
        ((1500, 748), (174, 269)),
        ((288, 845), (257,)),
    ]:
        for n in numbers:
            plan[groups[n]] = [pair]
    return plan


def initial(groups, words, check, joint):
    if len(groups) != 534 or groups != sorted(groups):
        raise ValueError('different group count or order')
    need, history, stages = six.protect(groups, FIRST, SPARES, check)
    if stages != [
        (FIRST, 534, 26700, {1: 66, 2: 7}),
        ((288,), 73, 2336, {1: 14, 2: 1}),
        ((845,), 15, 1245, {1: 14, 2: 1}),
        ((748,), 15, 150, {1: 14, 2: 1}),
        ((1448,), 15, 1440, {1: 14, 2: 1}),
        ((280,), 15, 3120, {1: 14, 2: 1}),
    ]:
        raise ValueError('different individual checks')
    plan = first_plan(groups)
    preserve(groups, words, history, plan)
    credits = Counter({a: len(pairs) for a, pairs in plan.items()})
    if not credits <= need or need - credits != {groups[n]: 1 for n in (198, 201, 439)}:
        raise ValueError('different deficits')
    keys = six.joint_keys(credits, history, plan)
    if len(keys) != 17:
        raise ValueError('changed joint count')
    g.verify_joint(keys, joint(keys))
    print('Initial', stages, Counter(t for _, t, _ in history), 'joint', len(keys))
    return need - credits, history, plan


def guard(groups, words, need, history, plan, check, joint):
    # One unfilled vote per region. No backup below may have been counted.
    ordered = sorted(need)
    for i in (819, 1052, 296):
        rivals, rows = check(ordered, (i,))
        if rivals[i] != words[i] or six.losses(ordered, (i,), rivals, rows) != need:
            raise ValueError('different spare threats')
        history.extend(rows)
    preserve(groups, words, history, plan)
    used = {a: {i for pair in plan.get(a, ()) for i in pair} for a in ordered}
    if any(paths & {288, 819, 1052, 296} for paths in used.values()):
        raise ValueError('repeated reserve')
    subset = {groups[n]: 1 for n in (198, 201)}
    keys = six.joint_keys(subset, history, {a: [(288, 819)] for a in subset})
    if len(keys) != 3:
        raise ValueError('different 288 and 819 count')
    g.verify_joint(keys, joint(keys))
    risks = defaultdict(list)
    for (a, i, word), tag, _ in history:
        if a == CONTROL and tag == 'unprotected':
            risks[i].append(words[i].index(word))
    if any(risks[i] != ids for i, ids in (
            (288, [11]), (819, [322]), (1052, [95]), (296, [115, 170, 324, 434, 666]))):
        raise ValueError('changed final challenges')
    return risks


def challenge(words, indices):
    return tuple((i, words[i][ix]) for i, ix in indices)


def final_vote(data, truth, leader, words, risks, joint, triple, score):
    def witness(cs, z):
        (ids, original, high, lost), signs = score(cs, z)
        if (not set(CONTROL) <= set(ids) or not len(ids) <= original <= high
                or not set(dict(cs)) <= set(lost) or signs != (True,)*len(cs)):
            raise ValueError('different final witness')
        print('Final witness', tuple((i, words[i].index(w)) for i, w in cs),
              ids, original, high, lost)

    # Enumerate every 296 challenger left with 288 or 819. Include two
    # controls for the rejected 1052 replacement.
    keys = [(CONTROL, i, words[i][ix], r, words[r][iy])
            for i, r in ((288, 819), (288, 1052), (288, 296), (819, 296), (819, 1052))
            for ix in risks[i] for iy in risks[r]]
    if len(keys) != 13 or len(set(keys)) != 13:
        raise ValueError('incomplete final pairs')
    for expected, (key, tag, z) in zip(keys, joint(keys), strict=True):
        if key != expected:
            raise ValueError('different final pair')
        _, i, word, r, other = key
        ix = words[r].index(other)
        if r == 296 and ix not in ({666} if i == 288 else {115, 170, 666}):
            # g.joint verifies the integer proof before returning it.
            if tag not in ('excluded', 'reused'):
                raise ValueError('unresolved 296 challenger')
        elif tag == 'witness':
            witness(((i, word), (r, other)), z)
        else:
            raise ValueError('missing pair control')

    base = ((288, 11), (819, 322))
    wrong = challenge(words, base + ((1052, 95),))
    tag, z = triple(wrong)
    if tag != 'witness':
        raise ValueError('missing failed replacement')
    witness(wrong, z)

    # Four of five remaining 296 challengers were excluded with 288 alone.
    # Even omitting 547, the fifth cannot coincide with both other losses.
    needed = challenge(words, base + ((296, 666),))
    tag, z = triple(needed)
    if tag != 'excluded':
        raise ValueError('no final vote')
    p.q.confirm_many(data, truth, (1049, 1315), leader, z, p.ends, needed)
    print('Final exclusion terms', len(z))


def prepare(root, truth, choices, views, *, observe=None):
    data, cuts, solve, leader, previous, levels = x.prepare(root, truth, choices, views)
    groups = levels[3]
    check = x.w.u.check_factory(data, truth, choices, leader, previous)
    owner, words = p.s.n.m.challengers(choices, data, endpoints=p.ends, indices=p.h.WATCH)
    if owner != leader or tuple(len(words[i]) for i in p.h.WATCH) != p.COUNTS:
        raise ValueError('different challenger lists')

    def joint(keys):
        return list(g.joint(truth, choices, data, leader, keys, endpoints=p.ends))

    def score(cs, z):
        result = j.rank_paths(truth, leader, data, z, root/'vote', root/'rank',
                              watched=p.h.WATCH, endpoints=p.ends)
        signs = tuple(x.v.margin(word, leader, p.q.cube.combine(*p.ends(data, i), z)) > 0
                      for i, word in cs)
        if observe is not None:
            observe(cs, result)
        return result, signs

    def pair_score(key, z):
        _, i, word, r, other = key
        return score(((i, word), (r, other)), z)

    need, history, plan = initial(groups, words, check, joint)
    keys = counterexamples(groups, words, history)
    audit(groups, keys, joint(keys), pair_score)
    risks = guard(groups, words, need, history, plan, check, joint)
    pool = sorted(set().union(*(c.keys() for c in choices.values())) - {truth})

    def triple(cs):
        blocks = [p.q.build(data, i, truth, pool, p.ends) for i in CONTROL]
        blocks.extend(p.q.build(data, i, word, [leader], p.ends) for i, word in cs)
        return p.q.strict(data, blocks, truth, CONTROL, endpoints=p.ends)

    final_vote(data, truth, leader, words, risks, joint, triple, score)
    print('All three-path regions covered', len(groups), len(history))
    return data, cuts, solve, leader, previous + history, levels


def report(root, truth, choices, views):
    prepare(root, truth, choices, views)


if __name__ == '__main__':
    with TemporaryDirectory() as tmp:
        p.s.d.reproduce(Path(tmp), report)
