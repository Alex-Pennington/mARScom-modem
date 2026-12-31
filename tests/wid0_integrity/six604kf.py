# SPDX-License-Identifier: GPL-3.0-or-later
"""Necessary conditions for an outright correct win at six votes, release 30."""
from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path
from tempfile import TemporaryDirectory

import seven604ke as u

b, g, k = u.b, u.g, u.k
FIRST = (366, 1500, 279, 288, 1448, 845)
SPARES = (280, 1052, 819, 904)


def classify(data, truth, paths, cuts, sevens, solve, score):
    groups = sorted(a for a in b.survivors(paths, cuts, 6) if len(a) == 6)
    inherited = {v for old in sevens for v in combinations(old, 6)}
    if len(groups) != 460 or len(inherited) != 348 or not inherited <= set(groups):
        raise ValueError('different starting census')
    extra, scores, direct = [], {}, 0
    for ids in groups:
        if ids in inherited or any(set(x) <= set(ids) for x in extra):
            continue
        tag, z = solve(ids)
        if tag == 'excluded':
            extra.extend(b.reduce_proof(data, truth, ids, z))
            direct += 1
        elif tag == 'witness':
            scores[ids] = score(ids, z)
        else:
            raise ValueError('unresolved six')
    final = cuts+extra
    left = list(b.survivors(paths, final, 5))
    accepted = inherited | set(scores)
    if (direct != 46 or len(scores) != 10 or len(extra) != 47
            or Counter(map(len, left)) != {5: 647, 6: 358, 7: 130, 8: 26, 9: 2}
            or accepted != {a for a in left if len(a) == 6}
            or set(sevens) != {a for a in left if len(a) == 7}
            or len({v for a in accepted for v in combinations(a, 5)}) != 598
            or any(n != 6 or not 6 < old <= high for n, old, high in scores.values())):
        raise ValueError('different census or scores')
    print('Direct', direct, 'feasible', len(accepted), 'scores', list(scores.values()))
    return sorted(accepted), final


def certificates(data, truth, choices, leader, groups, paths, previous, *, endpoints=k.ends):
    """One relaxed LP suffices for an exclusion. Never use its positive proposal."""
    who, rivals = g.s.n.m.challengers(choices, data, endpoints=endpoints, indices=paths)
    if (who != leader or who == truth or set(rivals) != set(paths)
            or not groups or set(paths) & set().union(*groups)):
        raise ValueError('different rival or overlapping paths')
    pool = sorted(set().union(*(v.keys() for v in choices.values()))-{truth})
    terms = {j: g.q.build(data, j, truth, pool, endpoints) for j in set().union(*groups)}
    known = defaultdict(dict)
    for (_, j, v), tag, proof in previous:
        if tag in ('excluded', 'reused') and j in paths:
            known[j, v][frozenset(i for _, i, _, _ in proof if i != j)] = proof
    yield rivals
    for j in paths:
        for v in rivals[j]:
            conflict = g.q.build(data, j, v, [leader], endpoints)
            saved = known[j, v]
            for ids in groups:
                proof = next((z for support, z in saved.items() if support.issubset(ids)), None)
                tag = 'reused'
                if proof is None:
                    # Keep all named paths as necessary inequalities. Request no
                    # trellis refinement. Treat every non-exclusion as a lost vote.
                    status, z = g.q.strict(data, [terms[i] for i in ids]+[conflict],
                                           truth, (), limit=1, endpoints=endpoints)
                    if status != 'excluded':
                        yield (ids, j, v), 'unprotected', None
                        continue
                    tag, proof = 'excluded', z
                    saved[frozenset(i for _, i, _, _ in proof if i != j)] = proof
                g.q.confirm(data, truth, ids, v, leader, proof, endpoints, j)
                yield (ids, j, v), tag, proof


def losses(groups, paths, rivals, rows):
    if (not groups or len(groups) != len(set(groups)) or not paths or len(paths) != len(set(paths))
            or set(paths) != set(rivals) or set(paths) & set().union(*groups)
            or any(not v or len(v) != len(set(v)) for v in rivals.values())):
        raise ValueError('invalid targets')
    pending = {(a, j, v) for a in groups for j in paths for v in rivals[j]}
    lost = set()
    for key, tag, _ in rows:
        if key not in pending or tag not in ('excluded', 'reused', 'unprotected'):
            raise ValueError('unexpected check')
        pending.remove(key)
        if tag == 'unprotected':
            lost.add(key[:2])
    if pending:
        raise ValueError('missing check')
    return Counter(a for a, j in lost)


def reduce_need(need, used, paths, rivals, rows):
    """Credit a path at most once, and only where all its challenges fail."""
    if (not need or min(need.values()) <= 0 or set(used).intersection(paths)
            or any(tuple(sorted(set(a))) != a for a in need)):
        raise ValueError('invalid coverage or repeated path')
    threatened = losses(sorted(need), paths, rivals, rows)
    return need - Counter({a: len(paths)-threatened[a] for a in need})


def protect(groups, first, spares, check):
    if (not first or not groups or len(set(groups)) != len(groups)
            or any(len(a) != len(first) for a in groups)):
        raise ValueError('invalid regions')
    need = Counter({a: len(first) for a in groups})
    used, history, obligations = set(), [], []
    for paths in (first, *((i,) for i in spares)):
        if not need:
            break
        targets = sorted(need)
        rivals, rows = check(targets, paths)
        need = reduce_need(need, used, paths, rivals, rows)
        used.update(paths)
        history.extend(rows)
        obligations.append((paths, len(targets), len(rows), dict(Counter(need.values()))))
    return need, history, obligations


def joint_keys(need, history, plan):
    """One extra guaranteed vote for each disjoint pair that cannot both fall."""
    risks = defaultdict(list)
    for (a, i, v), tag, _ in history:
        if tag == 'unprotected':
            risks[a, i].append(v)
    if set(plan) != set(need):
        raise ValueError('missing residual set')
    keys = []
    for a, pairs in plan.items():
        used = {i for pair in pairs for i in pair}
        if len(pairs) != need[a] or len(used) != 2*need[a] or used.intersection(a):
            raise ValueError('insufficient or overlapping pairs')
        for i, j in pairs:
            if not risks[a, i] or not risks[a, j]:
                raise ValueError('already credited or untested')
            keys.extend((a, i, v, j, w) for v in risks[a, i] for w in risks[a, j])
    if len(keys) != len(set(keys)):
        raise ValueError('repeated challenge')
    return keys


def settle(sets, check):
    if 748 in FIRST + SPARES:
        raise ValueError('last spare already counted')
    need, history, stages = protect(sets, FIRST, SPARES, check)
    if ([x[2] for x in stages] != [25418, 2100, 1128, 318, 348]
            or {sets.index(a): n for a, n in need.items()} != {106: 1, 109: 1, 244: 1,
                                                               247: 1, 318: 2, 356: 1}):
        raise ValueError('different residual coverage')
    # Use 748 only for two unresolved regions after exhausting the other paths.
    last = [sets[109], sets[247]]
    rivals, rows = check(last, (748,))
    missing = losses(last, (748,), rivals, rows)
    if len(rows) != 12 or missing != {last[1]: 1}:
        raise ValueError('different last spare')
    del need[last[0]]
    history.extend(rows)
    plan = {sets[i]: pairs for i, pairs in {
        106: [(280, 1448)], 244: [(1052, 1448)], 247: [(748, 1448)],
        318: [(819, 845), (280, 1500)], 356: [(819, 1448)]
    }.items()}
    keys = joint_keys(need, history, plan)
    if len(keys) != 13:
        raise ValueError('incomplete pair counts')
    print('Stages', stages, 'supplement', len(rows), 'joint', len(keys))
    return history, keys


def simultaneous(data, truth, choices, leader, region, history):
    """Control. Test whether five losses on the first ten paths can really coexist."""
    pool = sorted(set().union(*(v.keys() for v in choices.values()))-{truth})
    fixed = [g.q.build(data, i, truth, pool, k.ends) for i in region]
    extra = []
    for j, index in ((1448, 0), (1052, 1), (280, 0), (819, 1), (904, 1)):
        rivals = [v for (a, i, v), t, _ in history
                  if a == region and i == j and t == 'unprotected']
        if index >= len(rivals):
            raise ValueError('missing control challenge')
        extra.append(g.q.build(data, j, rivals[index], [leader], k.ends))
    tag, z = g.q.strict(data, fixed+extra, truth, region, endpoints=k.ends)
    if tag != 'witness':
        raise ValueError('missing five-loss control')
    return z


def prepare(root, truth, choices, views):
    data, paths, cuts, solve, leader, previous, sevens = u.prepare(root, truth, choices, views)
    sets, final = classify(data, truth, paths, cuts, sevens, solve, lambda ids, x: u.d.rank_all(
        truth, leader, data, ids, x, root/'vote', root/'rank'))

    def check(groups, targets):
        stream = certificates(data, truth, choices, leader, groups, targets, previous)
        return next(stream), list(stream)

    history, keys = settle(sets, check)
    g.verify_joint(keys, list(g.joint(truth, choices, data, leader, keys, endpoints=k.ends)))
    z = simultaneous(data, truth, choices, leader, sets[109], history)
    scores = u.d.rank_all(truth, leader, data, sets[109], z, root/'vote', root/'rank')
    print('Simultaneous control', scores)
    return data, paths, final, solve, leader, history, sets


def report(root, truth, choices, views):
    prepare(root, truth, choices, views)


if __name__ == '__main__':
    with TemporaryDirectory() as tmp:
        k.e.s.d.reproduce(Path(tmp), report)
