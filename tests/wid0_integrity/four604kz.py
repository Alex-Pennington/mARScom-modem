# SPDX-License-Identifier: GPL-3.0-or-later
"""Release 32. Test a four-vote floor for the original incorrect payload."""
from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path
from tempfile import TemporaryDirectory

import three604ky as y

p, g, six = y.p, y.g, y.six
FIRST = (366, 1500, 279, 288)
SPARES = (845, 748, 1448, 280, 819, 1052)
FOCUS = (253, 407, 476, 530)
PAIRS = {
    286: ((1500, 288), (845, 1448)),
    288: ((288, 748),),
    403: ((288, 748),),
    442: ((819, 1052),),
    445: ((819, 1052),),
    447: ((288, 819),),
    708: ((366, 845),),
    725: ((366, 845),),
}


def protect(groups, check):
    if len(groups) != 772 or groups != sorted(groups) or groups[286] != FOCUS:
        raise ValueError('unexpected four-path census')
    need, history, stages = six.protect(groups, FIRST, SPARES, check)
    if stages != [
        (FIRST, 772, 63304, {1: 63, 2: 4}),
        ((845,), 67, 5561, {1: 18, 2: 4}),
        ((748,), 22, 220, {1: 18, 2: 4}),
        ((1448,), 22, 2112, {1: 16, 2: 4}),
        ((280,), 20, 4160, {1: 16, 2: 4}),
        ((819,), 20, 6720, {1: 14, 2: 4}),
        ((1052,), 18, 7668, {1: 7, 2: 1}),
    ] or sum(t == 'unprotected' for _, t, _ in history) != 425:
        raise ValueError('changed individual coverage')
    print('Individual', stages, Counter(t for _, t, _ in history))
    return need, history


def protect_controls(groups, words, history, plan, observations):
    """Require prior simultaneous losses, even when some paths go untested."""
    tested, risks = defaultdict(set), defaultdict(set)
    for (a, i, w), tag, _ in history:
        tested[a].add(i)
        if tag == 'unprotected':
            risks[a, i].add(w)
    counts = Counter()
    for cs, (a, original, high, lost) in observations:
        if len(a) != 4:
            continue
        if a not in groups or not 4 <= original <= high or not set(dict(cs)) <= set(lost):
            raise ValueError('different four-path observation')
        y.x.w.allow_loss(a, set(lost), tested, risks, plan)
        if any(i in tested[a] and w not in risks[a, i] for i, w in cs):
            raise ValueError('excluded a witnessed challenge')
        counts[groups.index(a)] += 1
        if a == groups[713] and dict(cs) != {819: words[819][322], 296: words[296][666]}:
            raise ValueError('different 819 and 296 control')
    if counts != {433: 4, 447: 3, 713: 1}:
        raise ValueError('missing observed control')


def settle(groups, words, need, history, observations, joint):
    plan = {groups[n]: pairs for n, pairs in PAIRS.items()}
    protect_controls(groups, words, history, plan, observations)
    keys = six.joint_keys(need, history, plan)
    if len(keys) != 11:
        raise ValueError('different joint obligations')
    g.verify_joint(keys, joint(keys))
    print('Additional votes', sum(need.values()), 'in', len(need), 'groups')


def condition(a, words, i, ix, r, iy):
    return a, i, words[i][ix], r, words[r][iy]


def excludes(a, ix):
    """Only for 845 index 72 with 1448 index 13 or 23 in this four-path set."""
    if not a or not set(a) <= set(FOCUS) or ix not in (13, 23):
        raise ValueError('outside the subset test')
    return 476 in a or (407 in a and (530 in a or (ix == 13 and 253 in a)))


def controls(words, history, joint, score):
    # The entire outstanding 845 by 1448 product in group 286. The
    # shorter subsets need not exclude the other individual challengers.
    expected = {845: [72], 1448: [13, 23], 748: [6]}
    for i, indices in expected.items():
        open_words = [w for (a, j, w), t, _ in history
                      if a == FOCUS and i == j and t == 'unprotected']
        if open_words != [words[i][ix] for ix in indices]:
            raise ValueError('different focus challengers')
    tests = {
        condition(FOCUS, words, 845, 72, 748, 6): False,
        condition(FOCUS, words, 748, 6, 1448, 13): False,
    }
    # Check each deletion, each pair and the three singletons not
    # already covered by a larger witness. Both full keys were settled.
    for size in (3, 2, 1):
        for a in combinations(FOCUS, size):
            for ix in (13, 23):
                if size == 1 and a != (476,) and (a != (407,) or ix == 23):
                    continue
                tests[condition(a, words, 845, 72, 1448, ix)] = excludes(a, ix)
    if len(tests) != 25:
        raise ValueError('different control count')
    seen = set()
    for key, tag, z in joint(list(tests)):
        if key not in tests or key in seen:
            raise ValueError('unexpected control')
        seen.add(key)
        if tests[key]:
            if tag not in ('excluded', 'reused'):
                raise ValueError('unconfirmed subset exclusion')
            continue
        if tag != 'witness':
            raise ValueError('missing simultaneous loss')
        a, i, v, r, w = key
        (ids, original, high, lost), signs = score(key, z)
        if (set(ids).intersection(FOCUS) != set(a) or not len(ids) <= original <= high
                or not {i, r} <= set(lost) or signs != (True, True)):
            raise ValueError('invalid ranked counterexample')
        print('Joint loss', a, i, words[i].index(v), r, words[r].index(w),
              ids, original, high, lost)
    if seen != tests.keys():
        raise ValueError('incomplete controls')


def prepare(root, truth, choices, views):
    observations = []

    def observe(cs, result):
        observations.append((cs, result))

    data, cuts, solve, leader, previous, levels = y.prepare(
        root, truth, choices, views, observe=observe)
    groups = levels[4]
    check = y.x.w.u.check_factory(data, truth, choices, leader, previous)
    owner, words = p.s.n.m.challengers(choices, data, endpoints=p.ends, indices=p.h.WATCH)
    if owner != leader or tuple(len(words[i]) for i in p.h.WATCH) != p.COUNTS:
        raise ValueError('changed watched words')

    def joint(keys):
        return list(g.joint(truth, choices, data, leader, keys, endpoints=p.ends))

    def score(key, z):
        rank = y.j.rank_paths(truth, leader, data, z, root/'vote', root/'rank',
                              watched=p.h.WATCH, endpoints=p.ends)
        _, i, v, r, w = key
        signs = tuple(y.x.v.margin(word, leader, p.q.cube.combine(*p.ends(data, path), z)) > 0
                      for path, word in ((i, v), (r, w)))
        return rank, signs

    need, history = protect(groups, check)
    settle(groups, words, need, history, observations, joint)
    controls(words, history, joint, score)
    print('All four-path regions covered', len(groups), len(history))
    return data, cuts, solve, leader, previous + history, levels


def report(root, truth, choices, views):
    prepare(root, truth, choices, views)


if __name__ == '__main__':
    with TemporaryDirectory() as tmp:
        p.s.d.reproduce(Path(tmp), report)
