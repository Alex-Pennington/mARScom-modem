# SPDX-License-Identifier: GPL-3.0-or-later
"""Rebuild the necessary conditions after freeing one more strict digit."""
from collections import Counter
from itertools import combinations
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np

import challenge604jl as q

j = q.joint.j
d = j.d


def release(views):
    base, other, raw, full, old = views
    order = d.f.p.order(d.t.z.agreement(raw), d.t.z.agreement(full))
    wire = q.cube.WIRE
    frozen = np.isin(wire, order[25:])
    if not np.array_equal(~old, frozen) or len(order) != 36 or order[24] != 22:
        raise ValueError('unexpected prior mask')
    digit = order[25]
    exposed = old | (wire == digit)
    return digit, (base, other, raw, full, exposed)


def ends(views, i):
    base, _, raw, full, exposed = views
    if exposed.sum() != 60 or not np.all(exposed[d.c.ORDER[::2]] == exposed[d.c.ORDER[1::2]]):
        raise ValueError('expected 30 paired digits')
    return q.cube.endpoints(np.where(exposed, raw[i], base[i]),
                            np.where(exposed, full[i], base[i]))


def bounds(truth, choices, views, solve, *, expand=release, endpoints=ends):
    digit, data = expand(views)
    base, _, raw, full, exposed = data
    rows = [(next(iter(choices[i])), 1) for i in range(1536)]
    counts, _, leader = d.c.vote.tally(rows)
    positions = [i for i, (w, _) in enumerate(rows) if w == leader]
    a, b = np.where(exposed, raw, base), np.where(exposed, full, base)
    favorable = d.t.reach.extreme(q.cube.signs([truth])[0], a, b, True)
    adverse = d.t.reach.extreme(q.cube.signs([leader])[0], a[positions], b[positions], False)
    results = solve(np.vstack((favorable, adverse)))
    if (len(positions) != 175 or len(results) != 1711 or any(n != 1 for w, n in results)):
        raise ValueError('unexpected extrema or ties')
    possible = {i for i, (w, _) in enumerate(results[:1536]) if w == truth}
    if not {i for i, _ in j.EXPECTED} <= possible:
        raise ValueError('non-nested truth access')
    checks = {}
    for i, (v, _) in zip(positions, results[1536:], strict=True):
        checks[i] = q.f.classify(leader, *endpoints(data, i), v)
    return digit, data, possible, checks


def paired(truth, choices, views, possible, *, endpoints=ends):
    pool = sorted(set().union(*(v.keys() for v in choices.values()))-{truth})
    access = {}
    for i in sorted(possible):
        a, b = endpoints(views, i)
        proof = q.cube.solve(truth, pool, a, b)
        access[i] = q.cube.verify(truth, a, b, proof)
    if not {i for i, tag in j.EXPECTED if tag == 'unique'} <= {i for i in access if access[i] == 'unique'}:
        raise ValueError('lost a paired path')
    return access


def common(truth, choices, views, access, full_digit=None):
    paths = {i: ends(views, i) for i, tag in sorted(access.items()) if tag == 'unique'}
    if full_digit is not None:
        wire = q.cube.WIRE
        for a, b in paths.values():
            for i in np.flatnonzero(wire == full_digit):
                a[i] = b[i]
    if len(paths) != 6:
        raise ValueError('unexpected search size')
    rivals = sorted(set().union(*(group.keys() for group in choices.values()))-{truth})
    rejected = 0
    for size in range(6, 0, -1):
        for ids in combinations(paths, size):
            status, _, weights = q.joint.optimize(truth, {i: paths[i] for i in ids}, rivals)
            if status == 'unique':
                return ids, rejected, weights
            rejected += 1
    raise ValueError('no simultaneous win')


def challengers(choices, views, *, endpoints=ends, indices=(279, 280, 1500)):
    rows = [(next(iter(choices[i])), 1) for i in range(1536)]
    _, _, leader = d.c.vote.tally(rows)
    ref = q.cube.signs([leader])[0]
    found = {}
    for i in indices:
        if rows[i][0] != leader:
            raise ValueError('not an original vote')
        a, b = endpoints(views, i)
        worst = [-v for v in q.cube.favorable(leader, [-x for x in a], [-y for y in b])]
        score = sum(int(s)*x for s, x in zip(ref, worst, strict=True))
        hits, done = q.f.e.above(worst, score)
        if not done:
            raise ValueError('incomplete candidates')
        found[i] = [v for _, v in hits if q.cube.lower(a, b, ref-q.cube.signs([v])[0]) < 0]
    return leader, found


def necessary(truth, choices, views, access, leader, found):
    pool = sorted(set().union(*(g.keys() for g in choices.values()))-{truth})
    correct = {i: q.build(views, i, truth, pool, ends) for i, t in access.items() if t == 'unique'}
    for size, indices in [(3, (279, 280, 1500)), (2, (280, 1500))]:
        for i in indices:
            for challenger in found[i]:
                challenge = q.build(views, i, challenger, [leader], ends)
                for ids in combinations(sorted(correct), size):
                    status, value = q.strict(views, [correct[k] for k in ids]+[challenge],
                                             truth, ids, endpoints=ends)
                    if status == 'excluded':
                        q.confirm(views, truth, ids, challenger, leader, value, ends, i)
                    yield size, i, ids, challenger, status


def verify(digit, access, checks, leader, found, shared, opposite, branches):
    if (digit != 27 or sorted(access.items()) != j.EXPECTED or len(checks) != 175
            or any(tag not in ('direct', 'alternative') for tag, _ in checks.values())):
        raise ValueError('different access or leader floor')
    if {i: len(v) for i, v in found.items()} != {279: 3, 280: 2, 1500: 1}:
        raise ValueError('different challenger sets')
    if len(shared[0]) != 3 or shared[1] < 22 or len(opposite[0]) != 1 or opposite[1] < 57:
        raise ValueError('unverified maximum')
    if leader is None or any(leader in others for others in found.values()):
        raise ValueError('wrong identity')
    wins = sorted(i for i, tag in access.items() if tag == 'unique')
    expected = {(n, i, ids, w, 'excluded')
                for n, indices in [(3, (279, 280, 1500)), (2, (280, 1500))]
                for i in indices for ids in combinations(wins, n) for w in found[i]}
    if set(branches) != expected:
        raise ValueError('distinct exclusions missing')
    seen = Counter((n, i) for n, i, ids, w, status in branches if status == 'excluded')
    if len(branches) != 165 or seen != {(3, 279): 60, (3, 280): 40, (3, 1500): 20,
                                       (2, 280): 30, (2, 1500): 15}:
        raise ValueError('incomplete joint proof')
    return seen


def report(root, truth, choices, views):
    digit, data, possible, checks = bounds(truth, choices, views,
                                           lambda rows: d.c.vote.winners(root/'vote', rows))
    access = paired(truth, choices, data, possible)
    leader, found = challengers(choices, data)
    shared = common(truth, choices, data, access)
    opposite = common(truth, choices, data, access, digit)
    branches = list(necessary(truth, choices, data, access, leader, found))
    print('Release', verify(digit, access, checks, leader, found, shared, opposite, branches))


if __name__ == '__main__':
    with TemporaryDirectory() as tmp:
        d.reproduce(Path(tmp), report)
