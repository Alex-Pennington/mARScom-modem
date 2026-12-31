# SPDX-License-Identifier: GPL-3.0-or-later
"""One more digit at a time, with a shared upper bound from the all-free extrema."""
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np

import frontier604jn as n

d, q = n.d, n.q
DIGITS = (36, 23, 39, 34, 24, 17, 35, 32, 28)
WATCH = (279, 280, 1500, 366)


def masks(views):
    _, (base, other, raw, full, mask) = n.release(views)
    order = d.f.p.order(d.t.z.agreement(raw), d.t.z.agreement(full))
    if tuple(order[27:]) != DIGITS or set(q.cube.WIRE[~mask]) != set(DIGITS):
        raise ValueError('unexpected frozen digits')
    for k in DIGITS:
        yield k, (base, other, raw, full, mask | (q.cube.WIRE == k))


def ends(data, i):
    base, _, raw, full, mask = data
    if (mask.shape != (80,) or mask.dtype != bool or mask.sum() != 64
            or not np.array_equal(mask[d.c.ORDER[::2]], mask[d.c.ORDER[1::2]])):
        raise ValueError('need 32 paired digits')
    return q.cube.endpoints(np.where(mask, raw[i], base[i]), np.where(mask, full[i], base[i]))


def eligible(truth, winners):
    if len(winners) != 1536 or any(count != 1 for _, count in winners):
        raise ValueError('incomplete or tied all-free bound')
    ids = [i for i, (w, _) in enumerate(winners) if w == truth]
    if len(ids) != 254 or not set(n.ACCESS) <= set(ids):
        raise ValueError('all-free set changed')
    return ids


def screen(truth, choices, views, solve):
    _, _, raw, full, _ = views
    ref = q.cube.signs([truth])[0]
    good = d.t.reach.extreme(ref, raw, full, True)
    ids = eligible(truth, solve(None, good))
    for k, data in masks(views):
        base, _, _, _, mask = data
        scores = np.where(mask, good[ids], base[ids])
        results = solve(k, scores)
        if len(results) != len(ids) or any(count != 1 for _, count in results):
            raise ValueError('missing or ambiguous extreme')
        possible = {i for i, (v, _) in zip(ids, results, strict=True) if v == truth}
        if not set(n.ACCESS) <= possible:
            raise ValueError('non-nested upper bound')
        access = n.m.paired(truth, choices, data, possible, endpoints=ends)
        paths = tuple(sorted(i for i, t in access.items() if t == 'unique'))
        if not {i for i, t in n.ACCESS.items() if t == 'unique'} <= set(paths):
            raise ValueError('lost feasible path')
        leader, found = n.m.challengers(choices, data, endpoints=ends, indices=WATCH)
        yield k, data, len(possible), paths, leader, found


def compatible(paths, solve):
    """Exact maximum for a bounded access list, keeping all feasible subsets."""
    if not 2 <= len(paths) <= 12 or len(set(paths)) != len(paths):
        raise ValueError('invalid or excessive search size')
    levels = {1: {(i,) for i in paths}}
    witnesses, tests = {}, {}
    for size in range(2, len(paths)+1):
        passed = set()
        tests[size] = 0
        for ids in n.combinations(sorted(paths), size):
            if not all(s in levels[size-1] for s in n.combinations(ids, size-1)):
                continue
            tests[size] += 1
            tag, _, weights = solve(ids)
            if tag == 'unique' and weights is not None:
                passed.add(ids)
                witnesses[ids] = weights
            elif tag != 'excluded':
                raise ValueError('incomplete subset test')
        if not passed:
            break
        levels[size] = passed
    return levels, tests, witnesses


def common(truth, choices, data, paths):
    rivals = sorted(set().union(*(v.keys() for v in choices.values()))-{truth})
    points = {i: ends(data, i) for i in paths}
    return compatible(paths, lambda ids: q.joint.optimize(truth, {i: points[i] for i in ids}, rivals))


EXPECTED = {
    36: (18, 9, 4, 5, 5, 1), 23: (22, 12, 4, 4, 2, 1), 39: (16, 11, 7, 26, 2, 1),
    34: (11, 7, 7, 9, 3, 1), 24: (12, 7, 9, 12, 6, 2), 17: (18, 9, 5, 7, 4, 4),
    35: (21, 12, 4, 4, 2, 1), 32: (11, 7, 4, 5, 2, 1), 28: (15, 8, 6, 4, 2, 3)
}


def check_screen(rows):
    if tuple(k for k, *_ in rows) != DIGITS or len({row[4] for row in rows}) != 1:
        raise ValueError('incomplete sensitivity scan')
    for k, _, count, paths, leader, found in rows:
        if (set(found) != set(WATCH) or any(leader in group or len(group) != len(set(group))
                                           for group in found.values())
                or (count, len(set(paths)), *(len(found[i]) for i in WATCH)) != EXPECTED[k]):
            raise ValueError('changed access or alternatives')


def tally(truth, leader, data, ids, weights, exe, rank):
    soft = [q.cube.combine(*ends(data, i), weights) for i in range(1536)]
    results = d.c.vote.winners(exe, soft)
    votes, _, _ = d.c.vote.tally(results)
    if tuple(i for i, (w, _) in enumerate(results) if w == truth) != ids:
        raise ValueError('unexpected correct votes')
    if d.certify(rank, {i: {w: soft[i]} for i, (w, _) in enumerate(results)}) != 1536:
        raise ValueError('unverified tally')
    return votes[truth], votes[leader], max(votes.values()), sum(results[i][0] == leader for i in WATCH)


def compare(seed, out, log, baseline, solve):
    """Negative control. Replace just digit 36 in the agreement rule with raw."""
    for word, truth, _, _, _, full, _, raw in d.c.vote.paired(seed, out, log):
        mask, _ = d.t.z.choose(raw, full)
        base = np.where(mask[q.cube.WIRE], full, raw)
        prior = baseline(word, base)
        if d.c.vote.evaluate(prior, truth)[1] != d.t.z.EXPECTED[seed, word][5]:
            raise ValueError('unexpected agreement count')
        test = np.where(q.cube.WIRE == 36, raw, base)
        new = solve(word, test) if mask[36] else prior
        result = d.t.z.analyze(prior, new, truth)
        yield word, bool(mask[36]), result


def verify_front(levels, tests, witnesses):
    if tests != {2: 36, 3: 65, 4: 63, 5: 33, 6: 7, 7: 0}:
        raise ValueError('different pruning')
    if {i: len(group) for i, group in levels.items()} != {1: 9, 2: 33, 3: 62, 4: 63, 5: 33, 6: 7}:
        raise ValueError('different shared ceiling')
    for k in range(2, 7):
        for ids in levels[k]:
            if (ids not in witnesses or len(ids) != k
                    or not all(t in levels[k-1] for t in n.combinations(ids, k-1))):
                raise ValueError('missing witness or subset')
    if any(witnesses[ids][36] != 0 for ids in levels[6]):
        raise ValueError('different blend on digit 36')


def report(root, truth, choices, views):
    rows = list(screen(truth, choices, views, lambda k, x: d.c.vote.winners(root/'vote', x)))
    check_screen(rows)
    print('Sensitivity', EXPECTED, flush=True)
    k, data, _, paths, leader, _ = rows[0]
    if k != 36 or paths != (125, 253, 407, 547, 644, 873, 974, 1049, 1315):
        raise ValueError('different access paths')
    levels, tests, witnesses = common(truth, choices, data, paths)
    verify_front(levels, tests, witnesses)
    for ids in sorted(levels[6]):
        result = tally(truth, leader, data, ids, witnesses[ids], root/'vote', root/'rank')
        print('Shared', ids, result, flush=True)
        if result[0] != 6 or result[1] <= 6 or result[2] <= result[1] or result[3] != 4:
            raise ValueError('inspect different maximum witness')


RAW = {(40126412, 8): (True, (0, 0, 0, 0, 223, 229, 62, 28, True)),
       (40126433, 2): (False, (1105, 0, 0, 1105, 1, 1105, 64, 0, True)),
       (40126433, 5): (True, (72, 0, 2, 70, 3, 289, 63, 20, True)),
       (4803671, 6): (False, (1136, 0, 0, 1136, 1, 1136, 64, 0, True)),
       (4909157, 3): (False, (658, 0, 0, 658, 1, 658, 64, 0, True))}


def control(seed, out, log, solve):
    results = {(seed, w): (changed, r) for w, changed, r in compare(seed, out, log, solve, solve)}
    if not results or results != {k: v for k, v in RAW.items() if k[0] == seed}:
        raise ValueError('agreement control mismatch')
    print('Raw', results, flush=True)


if __name__ == '__main__':
    with TemporaryDirectory() as tmp:
        root = Path(tmp)
        d.c.vote.depth.compile_audit(root/'rank')

        def paired(seed, out, log, solve):
            control(seed, out, log, solve)
            if seed == d.f.KEY[0]:
                report(root, *d.collect(out, log, solve))

        d.t.z.c.gap.reproduce(root, paired)
