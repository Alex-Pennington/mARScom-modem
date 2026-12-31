# SPDX-License-Identifier: GPL-3.0-or-later
"""Test a six-vote lower bound for the original wrong word at release 32."""
from collections import Counter, defaultdict
from pathlib import Path
from tempfile import TemporaryDirectory

import floor604kn as old
import six604kv as v

u, p, j, g = v.u, v.p, v.j, v.u.g
FIRST, SPARES = old.FIRST, old.SPARES


def allow_loss(a, paths, tested, risks, plan):
    """No individual or joint credit can contradict a ranked simultaneous loss."""
    if any(i in tested[a] and not risks[a, i] for i in paths):
        raise ValueError('credited an observed individual loss')
    if any(set(pair) <= paths for pair in plan.get(a, ())):
        raise ValueError('credited an observed joint loss')


def controls(groups, previous, history, plan):
    projected = u.seven.check_double_loss(v.k.PARENT, groups, previous, history, plan, size=6)
    if not set(v.LIMITS) <= set(projected):
        raise ValueError('missing high-weight controls')
    tested, risks = defaultdict(set), defaultdict(set)
    for (a, i, w), tag, _ in history:
        tested[a].add(i)
        if tag == 'unprotected':
            risks[a, i].add(w)
    parent = {(i, w) for (b, i, w), tag, _ in previous
              if b == v.TRIPLE and tag == 'unprotected'}
    if Counter(i for i, _ in parent) != {748: 2, 1448: 1, 280: 1}:
        raise ValueError('changed parent threats')
    for n in v.CHILDREN:
        a = groups[n]
        allow_loss(a, {748, 1448, 280}, tested, risks, plan)
        # Retain both 748 alternatives in this check. Only one was needed
        # in the simultaneous example. An untested path supplies no vote.
        if any(i in tested[a] and w not in risks[a, i] for i, w in parent):
            raise ValueError('changed projected challenge')
    allow_loss(groups[237], {280, 819, 1052}, tested, risks, plan)
    return len(projected)


def compare(truth, leader, prior, previous, history):
    """Match actual words, not positions in the two challenger lists."""
    def index(records, expected):
        result = {}
        for key, tag, proof in records:
            ids, i, v = key
            if len(ids) != 6 or i not in FIRST:
                continue
            if key in result or tag not in ('unprotected', 'excluded', 'reused'):
                raise ValueError('duplicate or unexpected condition')
            result[key] = tag, proof
        if len(result) != expected:
            raise ValueError('incomplete comparison')
        return result

    before, after = index(previous, 25418), index(history, 62650)
    if not before.keys() <= after.keys():
        raise ValueError('lost prior condition')
    changes = Counter()
    added = set()
    for key, (tag, z) in after.items():
        a, i, word = key
        past, proof = before.get(key, ('absent', None))
        if tag == 'unprotected' and past != 'unprotected':
            added.add(key)
            if past == 'absent':
                changes['new'] += 1
            else:
                p.q.confirm(prior, truth, a, word, leader, proof, p.h.ends, i)
                changes['widened'] += 1
        elif past == 'unprotected':
            if tag == 'unprotected':
                changes['still'] += 1
            else:
                p.q.confirm(prior, truth, a, word, leader, z, p.h.ends, i)
                changes['replayed'] += 1
    if changes != {'new': 1, 'widened': 4, 'still': 385, 'replayed': 44}:
        raise ValueError('different release comparison')
    print('Matched first stage', changes)
    return added


def settle(groups, previous, check, joint):
    if groups != sorted(groups) or v.e.km.membership(groups) != v.e.km.PRIOR:
        raise ValueError('changed six-path groups')
    need, history, stages = u.six.protect(groups, FIRST, SPARES, check)
    if stages != [
        (FIRST, 358, 62650, {1: 296, 2: 3, 3: 1}),
        ((1448,), 300, 28800, {1: 47, 2: 1, 3: 1}),
        ((280,), 49, 10192, {1: 19, 2: 1, 3: 1}),
        ((819,), 21, 7056, {1: 3, 3: 1}),
        ((1052,), 4, 1704, {1: 2, 2: 1}),
        ((904,), 3, 1740, {1: 2, 2: 1}),
    ]:
        raise ValueError('different reserve coverage')
    plan = {groups[238]: [(748, 1448)], groups[244]: [(748, 1448)],
            groups[318]: [(1500, 845), (280, 819)]}
    projected = controls(groups, previous, history, plan)
    keys = u.six.joint_keys(need, history, plan)
    if len(keys) != 6:
        raise ValueError('changed pair coverage')
    g.verify_joint(keys, joint(keys))
    print('Stages', stages, Counter(t for _, t, _ in history), 'projections', projected,
          'joint exclusions', len(keys))
    return history


# Zero-based group, challenged path, index in the release-32 list.
CHANGED = ((289, 1500, 3), (289, 1500, 6), (318, 1500, 6), (348, 1500, 6), (289, 748, 2))
SUPPORT = (433, 974, 1049)


def paired(a, i, word, z, rank):
    """Reset just the shared digit. Require named paths rather than vote totals."""
    if len(z) != 40 or not 0 < z[24] <= p.q.cube.DEN:
        raise ValueError('no change at 24')
    restored = list(z)
    restored[24] = 0
    full, advantage = rank(z, i, word)
    base, old_advantage = rank(restored, i, word)
    expected = (set(a) - {253}) | ({1049} if 433 in a else set())
    if (full[0] != a or i not in full[3] or not advantage or i in base[3] or old_advantage
            or set(base[0]) != expected or 253 not in a
            or any(not len(actual) <= original <= high for actual, original, high, _ in (full, base))):
        raise ValueError('different paired switch')
    return full, base


def minimal(data, truth, leader, word, solve, rank, witnessed):
    # Two deletions already have fully ranked examples.
    tag, proof = solve(SUPPORT, 1500, word)
    if tag != 'excluded':
        raise ValueError('missing three-path exclusion')
    p.q.confirm(data, truth, SUPPORT, word, leader, proof, p.ends, 1500)
    a = (433, 1049, 1315)
    tag, z = solve(a, 1500, word)
    if tag != 'witness':
        raise ValueError('missing deletion witness')
    (actual, original, high, lost), advantage = rank(z, 1500, word)
    if (not set(a) <= set(actual) or 1500 not in lost or not advantage
            or not len(actual) <= original <= high):
        raise ValueError('invalid deletion witness')
    omitted = [set(SUPPORT) - set(ids) for ids in [*witnessed, actual]]
    if len(omitted) != 3 or {frozenset(s) for s in omitted} != {frozenset([i]) for i in SUPPORT}:
        raise ValueError('missing single deletion')
    print('Minimal support', SUPPORT, 'without 974', actual, original, high, lost)


def refine(data, truth, leader, groups, words, added, solve, rank):
    keys = [(groups[n], i, words[i][ix]) for n, i, ix in CHANGED]
    if set(keys) != added:
        raise ValueError('changed residual identities')
    witnessed = []
    for a, i, word in keys:
        tag, z = solve(a, i, word)
        if i == 1500 and word == words[1500][6] and groups.index(a) in (289, 318):
            if tag != 'witness':
                raise ValueError('missing newly possible displacement')
            full, base = paired(a, i, word, z, rank)
            witnessed.append(full[0])
            print('Paired', groups.index(a), z[24], full, base)
        elif tag == 'excluded':
            p.q.confirm(data, truth, a, word, leader, z, p.ends, i)
        else:
            raise ValueError('unresolved new challenge')
    minimal(data, truth, leader, words[1500][6], solve, rank, witnessed)


def prepare(root, truth, choices, views):
    data, cuts, solve, leader, previous, groups = v.prepare(root, truth, choices, views)

    def joint(keys):
        return list(g.joint(truth, choices, data, leader, keys, endpoints=p.ends))

    history = settle(groups, previous, u.check_factory(data, truth, choices, leader, previous), joint)
    return data, cuts, solve, leader, previous + history, groups


def report(root, truth, choices, views):
    data, _, _, leader, history, groups = prepare(root, truth, choices, views)
    prior, _, _, original, previous, old_groups = old.prepare(root, truth, choices, views)
    owner, words = p.s.n.m.challengers(choices, data, endpoints=p.ends, indices=(1500, 748))
    prior_owner, before = p.s.n.m.challengers(choices, prior, endpoints=p.h.ends, indices=(1500,))
    if (original != leader or owner != leader or prior_owner != leader or groups != old_groups
            or words[1500][6] != before[1500][3]):
        raise ValueError('different leader, groups or word')
    added = compare(truth, leader, prior, previous, history)
    pool = sorted(set().union(*(c.keys() for c in choices.values())) - {truth})

    def solve(a, i, word):
        terms = [p.q.build(data, path, truth, pool, p.ends) for path in a]
        terms.append(p.q.build(data, i, word, [leader], p.ends))
        return p.q.strict(data, terms, truth, a, endpoints=p.ends)

    def rank(z, i, word):
        result = j.rank_paths(truth, leader, data, z, root/'vote', root/'rank',
                              watched=j.WATCH + (1052, 904), endpoints=p.ends)
        soft = p.q.cube.combine(*p.ends(data, i), z)
        return result, v.margin(word, leader, soft) > 0
    refine(data, truth, leader, groups, words, added, solve, rank)


if __name__ == '__main__':
    with TemporaryDirectory() as tmp:
        p.s.d.reproduce(Path(tmp), report)
