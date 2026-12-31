# SPDX-License-Identifier: GPL-3.0-or-later
"""Release 32. Protect eight original votes using smaller necessary comparisons."""
from collections import Counter, defaultdict
from functools import lru_cache
from itertools import combinations
from pathlib import Path
from tempfile import TemporaryDirectory

import eight604kk as old
import rival604kr as r
import six604km as km

p, g, b = r.p, r.g, r.ceiling.b
TARGETS = r.WATCH[:8]


def shortlist(choices, truth, groups, previous):
    """Only a hint. Every exclusion still needs an integer proof on its own domain."""
    hints = {i: set(choices[i]) - {truth} for i in set().union(*groups)}
    for _, tag, proof in previous:
        if tag in ('excluded', 'reused'):
            for _, path, word, rival in proof:
                if path in hints and word == truth:
                    hints[path].add(rival)
    return hints


def screen(data, truth, choices, leader, groups, targets, previous, *, conservative=False):
    """In conservative mode charge every non-exclusion as a potential loss."""
    owner, found = p.s.n.m.challengers(choices, data, endpoints=p.ends, indices=targets)
    if (owner != leader or owner == truth or not groups or not targets
            or set(targets) & set().union(*groups)):
        raise ValueError('wrong leader or overlapping targets')
    yield found
    pool = sorted(set().union(*(v.keys() for v in choices.values())) - {truth})
    hints = shortlist(choices, truth, groups, previous)
    full = {i: p.q.build(data, i, truth, pool, p.ends) for i in hints}
    compact = {i: p.q.build(data, i, truth, sorted(words), p.ends) if words else full[i]
               for i, words in hints.items()}
    known = defaultdict(dict)

    def remember(i, v, proof):
        used = frozenset(j for _, j, _, _ in proof if j != i)
        known[i, v][used] = proof

    for (_, i, v), tag, proof in previous:
        if i in targets and tag in ('excluded', 'reused'):
            remember(i, v, proof)
    for i in targets:
        for v in found[i]:
            challenge = p.q.build(data, i, v, [leader], p.ends)
            for ids in groups:
                z = next((z for used, z in known[i, v].items() if used.issubset(ids)), None)
                tag = 'reused'
                if z is None:
                    blocks = [compact[j] for j in ids] + [challenge]
                    tag, z = p.q.strict(data, blocks, truth, (), limit=1, endpoints=p.ends)
                    if tag != 'excluded':
                        # A relaxed proposal cannot establish a displacement.
                        blocks = [full[j] for j in ids] + [challenge]
                        if conservative:
                            tag, z = p.q.strict(data, blocks, truth, (), limit=1, endpoints=p.ends)
                            if tag != 'excluded':
                                yield (ids, i, v), 'unprotected', None
                                continue
                        else:
                            tag, z = p.q.strict(data, blocks, truth, ids, endpoints=p.ends)
                        if tag == 'excluded':
                            for _, j, word, rival in z:
                                if j in ids and word == truth and rival not in hints[j]:
                                    hints[j].add(rival)
                                    compact[j] = p.q.build(data, j, truth, sorted(hints[j]), p.ends)
                    if tag == 'excluded':
                        remember(i, v, z)
                if tag in ('excluded', 'reused'):
                    p.q.confirm(data, truth, ids, v, leader, z, p.ends, i)
                elif tag != 'witness':
                    raise ValueError('incomplete strict challenge')
                yield (ids, i, v), tag, z


def classify(data, truth, cuts, solve, score):
    groups = sorted(a for a in b.survivors(p.k.PATHS, cuts, 8) if len(a) == 8)
    inherited = {x for a in r.NINES for x in combinations(a, 8)}
    if len(groups) != 124 or len(inherited) != 18 or not inherited <= set(groups):
        raise ValueError('changed starting groups')
    extra, scores, direct = old.partition(data, truth, groups, inherited, solve, score,
                                          endpoints=p.ends)
    final = cuts + extra
    possible = sorted(inherited | set(scores))
    remaining = list(b.survivors(p.k.PATHS, final, 7))
    if (direct != 40 or len(extra) != 46 or len(scores) != 8
            or Counter(map(len, remaining)) != {7: 218, 8: 26, 9: 2}
            or {a for a in remaining if len(a) >= 8} != set(possible) | set(r.NINES)
            or km.membership(possible) != km.UPPER[8]
            or any(n != 8 or not 8 <= first <= high for n, first, high, _ in scores.values())):
        raise ValueError('changed census, membership or control')
    print('Direct', direct, 'extra supports', len(extra), 'groups', len(possible),
          'controls', [(possible.index(a), s[:3]) for a, s in scores.items()])
    return possible, final


def witness_controls(groups, rivals, rows, rank):
    """Rank each distinct blend once. Check every condition it is used to witness."""
    kept = g.survivors(groups, rivals, rows, TARGETS)
    expected = {(a, 748, rivals[748][6]) for n, a in enumerate(groups) if n not in (11, 12)}
    expected.update((groups[n], 748, rivals[748][5]) for n in (6, 8))
    expected.add((groups[15], 1448, rivals[1448][35]))
    if len(rows) != 12454 or set(kept) != expected:
        raise ValueError('changed eight-vote challenge set')
    done = {}
    for (a, i, _), tag, weights in rows:
        if tag != 'witness':
            continue
        z = tuple(weights)
        if z not in done:
            done[z] = rank(z)
        actual, original, high, lost = done[z]
        if (actual not in groups and actual not in r.NINES or not set(a) <= set(actual)
                or i not in lost or not len(actual) <= original <= high):
            raise ValueError('incorrect displacement control')
    return Counter(len(a) for a, _, _, _ in done.values())


def settle(groups, check, rank, pair):
    rivals, rows = check(groups, TARGETS)
    controls = witness_controls(groups, rivals, rows, rank)
    need, history = old.initial(groups, rivals, rows)
    if len(need) != 24 or sum(need.values()) != 25 or need[groups[15]] != 2:
        raise ValueError('changed distinct losses')
    key = groups[15], 748, rivals[748][6], 1448, rivals[1448][35]
    result = pair(key)
    if len(result) != 1 or result[0][:2] != (key, 'witness'):
        raise ValueError('missing joint control')
    actual, original, high, lost = rank(tuple(result[0][2]))
    if (actual != key[0] or not 8 <= original <= high
            or set(lost) != {748, 1448}):
        raise ValueError('different simultaneous loss')

    def spare(sets, i):
        found, extra = check(sets, (i,))
        g.verify_joint([(a, i, v) for a in sets for v in found[i]], extra)
        return found, extra

    left, stages = old.supplement(need, history, (819, 1052), spare)
    if left or stages != [(819, 8064, 1, 1), (1052, 426, 0, 0)]:
        raise ValueError('incomplete spare coverage')
    print('Controls by actual correct count', controls, 'joint', original, high, lost,
          'stages', stages, 'history', Counter(tag for _, tag, _ in history))
    return history


def upper(data, truth, leader, groups, solve, score, pair, key):
    """The high-weight slice is disjoint from the original double-loss control."""
    ends = r.band(1, 4, 4)
    scores = {}
    for n, a in enumerate(groups):
        tag, z = solve(a)
        if tag == 'excluded':
            p.k.c.conflict(data, truth, a, z, endpoints=ends)
        elif tag == 'witness' and len(z) == 40 and z[24] == 0:
            physical = list(z)
            physical[24] = p.q.cube.DEN // 4
            scores[n] = score(a, physical)
        else:
            raise ValueError('unsettled group or changed upper control')
    if (len(groups) != 26 or set(scores) != {2, 15, 17}
            or any(n != 8 or not n <= old_count <= high for n, old_count, high, _ in scores.values())
            or scores[15][3] != (748,)):
        raise ValueError('different upper groups or displacement')
    rows = pair(key)
    if len(rows) != 1 or rows[0][:2] != (key, 'excluded') or key[0] != groups[15]:
        raise ValueError('upper double loss unresolved')
    # Drop the 748 assumption altogether. Only 1448 can be a challenge term.
    ids, i, _, j, w = key
    if (i, j) != (748, 1448):
        raise ValueError('wrong pair')
    p.q.confirm(data, truth, ids, w, leader, rows[0][2], ends, j)
    print('Upper controls', scores)


def prepare(root, truth, choices, views):
    data, cuts, solve, leader, nine = r.prepare(root, truth, choices, views)
    watched = r.WATCH + (r.SPARE,)

    def score(a, z):
        return r.j.rank_all(truth, leader, data, a, z, root/'vote', root/'rank', endpoints=p.ends)

    @lru_cache(maxsize=None)
    def rank(z):
        actual, first, high, lost = r.j.rank_paths(truth, leader, data, z, root/'vote', root/'rank',
                                                  watched=watched, endpoints=p.ends)
        if {748, 1448} <= set(lost) and z[24] != 0:
            raise ValueError('different double-loss control weight')
        return actual, first, high, lost

    groups, final = classify(data, truth, cuts, solve, score)
    prior = list(nine)
    rivals = {}
    counts = dict(zip(p.h.WATCH, p.COUNTS, strict=True))

    def check(sets, targets):
        scan = screen(data, truth, choices, leader, sets, targets, prior)
        found = next(scan)
        if set(found) != set(targets) or any(len(found[i]) != counts[i] for i in targets):
            raise ValueError('changed challenge list')
        rivals.update(found)
        rows = list(scan)
        prior.extend(rows)
        return found, rows

    history = settle(groups, check, rank,
                     lambda key: list(g.joint(truth, choices, data, leader, [key], endpoints=p.ends)))
    ends = r.band(1, 4, 4)
    key = groups[15], 748, rivals[748][6], 1448, rivals[1448][35]
    upper(data, truth, leader, groups, p.h.solver(data, truth, choices, p.k.PATHS, endpoints=ends),
          score, lambda k: list(g.joint(truth, choices, data, leader, [k], endpoints=ends)), key)
    return data, final, solve, leader, nine + history, groups


def report(root, truth, choices, views):
    prepare(root, truth, choices, views)


if __name__ == '__main__':
    with TemporaryDirectory() as tmp:
        p.s.d.reproduce(Path(tmp), report)
