# SPDX-License-Identifier: GPL-3.0-or-later
"""Bound the original wrong word across all seven-vote regions at release 32."""
from collections import Counter, defaultdict
from itertools import product
from pathlib import Path
from tempfile import TemporaryDirectory

import seven604kt as k

e, g, p = k.eight, k.g, k.p
seven = e.km.seven
six = seven.six
FIRST = e.TARGETS[:7]
SPARES = (280, 819, 1052, 904)


def check_controls(groups, previous, history, plan):
    # A feasible displacement in the parent remains possible on every subset.
    projected = seven.check_double_loss(k.PARENT, groups, previous, history, plan)
    if projected != [57, 59, 61, 65, 74, 83, 93, 107]:
        raise ValueError('changed projection indices')
    a = groups[101]
    # The scored example loses both reserves. This group needs neither.
    tested = {(i, tag) for (ids, i, _), tag, _ in history if ids == a}
    if ({i for i, _ in tested} != set(FIRST) or a in plan
            or any(tag not in ('excluded', 'reused') for _, tag in tested)):
        raise ValueError('contradicts group 101 reserve losses')


def check_factory(data, truth, choices, leader, previous):
    counts = dict(zip(p.h.WATCH, p.COUNTS, strict=True))

    def check(groups, targets):
        scan = e.screen(data, truth, choices, leader, groups, targets, previous,
                        conservative=True)
        found = next(scan)
        if set(found) != set(targets) or any(len(found[i]) != counts[i] for i in targets):
            raise ValueError('different challenge counts')
        return found, list(scan)
    return check


# Original indices in the release-31 challenger lists. Only the words transfer.
PRIOR = ((38, 748, 4), (50, 1448, 8), (101, 748, 5), (102, 748, 5),
         (102, 1448, 8), (105, 1448, 24), (107, 748, 4), (120, 748, 4),
         (123, 748, 4), (124, 748, 4), (124, 1448, 24), (128, 748, 4),
         (129, 748, 4))


def transfer(old, truth, choices, leader, groups, history):
    """Recheck formerly unprotected cases on the old, narrower domain."""
    owner, words = p.s.n.m.challengers(choices, old, endpoints=p.h.ends, indices=(748, 1448))
    if leader != owner or (len(words[748]), len(words[1448])) != (9, 64):
        raise ValueError('changed prior challenges')
    records = {key: (tag, proof) for key, tag, proof in history}
    pool = set().union(*(v.keys() for v in choices.values())) - {truth}
    outside = 0
    for n, i, ix in PRIOR:
        a, v = groups[n], words[i][ix]
        tag, proof = records.get((a, i, v), ('missing', None))
        if tag not in ('excluded', 'reused'):
            raise ValueError('missing formerly unresolved condition')
        p.q.confirm(old, truth, a, v, leader, proof, p.h.ends, i)
        outside += any(j in a and rival not in pool for _, j, _, rival in proof)
    print('Prior replays', len(PRIOR), 'using a rival outside the fixed pool', outside)
    return outside


def triples(groups, history):
    risks = defaultdict(lambda: defaultdict(set))
    for (a, i, v), tag, _ in history:
        if tag == 'unprotected':
            risks[a][i].add(v)
    wide = {n: sorted(risks[a]) for n, a in enumerate(groups) if len(risks[a]) >= 3}
    if wide != {28: [748, 819, 1448], **{n: [280, 748, 1448] for n in (57, 83, 125)}}:
        raise ValueError('different triple risks')
    for n in wide:
        indices = (748, 1448, 819 if n == 28 else 280)
        for words in product(*(sorted(risks[groups[n]][i]) for i in indices)):
            yield n, tuple(zip(indices, words, strict=True))


def simultaneous(data, truth, choices, leader, groups, history, score, replay=None):
    pool = sorted(set().union(*(v.keys() for v in choices.values())) - {truth})
    outcomes = Counter()
    for n, conditions in triples(groups, history):
        a = groups[n]
        if replay is None:
            terms = [p.q.build(data, i, truth, pool, p.ends) for i in a]
            terms.extend(p.q.build(data, i, v, [leader], p.ends) for i, v in conditions)
            tag, z = p.q.strict(data, terms, truth, a, endpoints=p.ends)
        else:
            tag, z = replay(n, conditions)
        if tag == 'excluded':
            p.q.confirm_many(data, truth, a, leader, z, p.ends, conditions)
        elif tag == 'witness' and n == 125:
            actual, original, high, lost = score(z)
            if actual != a or not 7 <= original <= high or set(lost) != {748, 1448, 280}:
                raise ValueError('different triple control')
            print('Group 125', len(actual), original, high, lost)
        else:
            raise ValueError('different or unresolved triple')
        outcomes[tag] += 1
    if outcomes != {'excluded': 5, 'witness': 1}:
        raise ValueError('incomplete triple coverage')


def settle(groups, previous, check):
    if e.km.membership(groups) != e.km.UPPER[7]:
        raise ValueError('changed seven-path groups')
    need, history, stages = six.protect(groups, FIRST, SPARES, check)
    if need or stages != [
        (FIRST, 130, 35230, {1: 103, 2: 11}),
        ((280,), 114, 23712, {1: 8, 2: 3}),
        ((819,), 11, 3696, {1: 4}),
        ((1052,), 4, 1704, {}),
    ]:
        raise ValueError('different reserve coverage')
    check_controls(groups, previous, history, {})
    print('Stages', stages, Counter(tag for _, tag, _ in history))
    return history


def prepare(root, truth, choices, views, *, projection_check=None):
    data, final, solve, leader, previous, groups = k.prepare(
        root, truth, choices, views, projection_check=projection_check)
    history = settle(groups, previous, check_factory(data, truth, choices, leader, previous))

    def score(z):
        return k.r.j.rank_paths(truth, leader, data, z, root/'vote', root/'rank',
                              watched=k.r.WATCH + (1052,), endpoints=p.ends)

    simultaneous(data, truth, choices, leader, groups, history, score)
    old = p.h.release(p.k.release(p.k.e.add23(next(p.s.masks(views))[1])))
    transfer(old, truth, choices, leader, groups, history)
    return data, final, solve, leader, previous + history, groups


def report(root, truth, choices, views):
    prepare(root, truth, choices, views)


if __name__ == '__main__':
    with TemporaryDirectory() as tmp:
        p.s.d.reproduce(Path(tmp), report)
