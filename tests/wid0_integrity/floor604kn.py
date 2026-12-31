# SPDX-License-Identifier: GPL-3.0-or-later
"""Protect six votes for a wrong word in every release-31 six-path region."""
from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory

import six604km as m

seven, h, j = m.seven, m.h, m.e.j
six, g = seven.six, seven.g
FIRST = j.WATCH[:6]
SPARES = j.WATCH[6:] + (1052, 904)
# Each pair of these paths really can lose together in the indicated region.
# Use index zero among each path's still-open challenges.
CONTROLS = ((318, 1448, 819), (318, 1448, 280), (356, 1500, 1448))


def pairs(sets):
    plan = {sets[i]: [(748, 1448)] for i in (112, 243, 244, 247, 250, 272, 296, 333)}
    plan[sets[318]] = [(1500, 845), (280, 819)]
    plan[sets[356]] = [(1500, 819)]
    return plan


def control_keys(sets, history, plan):
    keys = []
    for index, i, j2 in CONTROLS:
        a = sets[index]
        if any({i, j2} == set(pair) for pair in plan[a]):
            raise ValueError('credited a simultaneous loss')
        words = {}
        for (group, path, word), tag, _ in history:
            if group == a and path in (i, j2) and tag == 'unprotected':
                words.setdefault(path, word)
        if set(words) != {i, j2}:
            raise ValueError('missing control challenge')
        keys.append((a, i, words[i], j2, words[j2]))
    return keys


def controls(sets, keys, rows, score):
    if len(rows) != len(CONTROLS) or len(keys) != len(CONTROLS):
        raise ValueError('incomplete controls')
    for expected, (key, tag, weights) in zip(keys, rows, strict=True):
        if expected != key or tag != 'witness':
            raise ValueError('missing simultaneous witness')
        a, i, _, other, _ = key
        n, original, high, lost = score(a, weights)
        if n != 6 or not 6 <= original <= high or not {i, other} <= set(lost):
            raise ValueError('contradictory control scores')
        print('Concurrent losses', sets.index(a), i, other, n, original, high)


def settle(sets, previous, check, joint, score):
    if m.membership(sets) != m.PRIOR or sets != sorted(sets):
        raise ValueError('different six-vote regions')
    need, history, stages = six.protect(sets, FIRST, SPARES, check)
    if stages != [
        (FIRST, 358, 25418, {1: 310, 2: 1, 3: 1}),
        ((1448,), 312, 19968, {1: 62, 2: 1, 3: 1}),
        ((280,), 64, 5312, {1: 26, 2: 1, 3: 1}),
        ((819,), 28, 5404, {1: 9, 2: 1, 3: 1}),
        ((1052,), 11, 2585, {1: 9, 2: 1}),
        ((904,), 10, 2830, {1: 9, 2: 1}),
    ]:
        raise ValueError('different challenge coverage')
    eights = sorted({a for (a, _, _), _, _ in previous if len(a) == 8})
    if m.membership(eights) != m.UPPER[8]:
        raise ValueError('changed parent groups')
    plan = pairs(sets)
    projected = seven.check_double_loss(eights[15], sets, previous, history, plan, size=6)
    keys = six.joint_keys(need, history, plan)
    if len(keys) != 12:
        raise ValueError('different joint coverage')
    g.verify_joint(keys, joint(keys))
    tests = control_keys(sets, history, plan)
    controls(sets, tests, joint(tests), score)
    print('Six-vote stages', stages, Counter(t for _, t, _ in history),
          'projected groups', len(projected), 'joint exclusions', len(keys))
    return history


def prepare(root, truth, choices, views):
    data, cuts, solve, leader, previous, sets = m.prepare(root, truth, choices, views)

    def score(a, weights):
        return j.rank_all(truth, leader, data, a, weights, root/'vote', root/'rank')

    def joint(keys):
        return list(g.joint(truth, choices, data, leader, keys, endpoints=h.ends))

    history = settle(sets, previous, seven.screen(data, truth, choices, leader, previous),
                     joint, score)
    return data, cuts, solve, leader, previous + history, sets


def report(root, truth, choices, views):
    prepare(root, truth, choices, views)


if __name__ == '__main__':
    with TemporaryDirectory() as tmp:
        h.s.d.reproduce(Path(tmp), report)
