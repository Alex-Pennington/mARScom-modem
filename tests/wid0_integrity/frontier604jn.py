# SPDX-License-Identifier: GPL-3.0-or-later
"""Can freeing transmitted digit 18 break the common-weight obstruction?"""
from collections import Counter
from itertools import combinations
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np

import release604jm as m

q = m.q
d = m.d
ACCESS = {118: 'mixture', 125: 'unique', 253: 'unique', 407: 'unique', 547: 'unique',
          599: 'single', 644: 'unique', 873: 'mixture', 974: 'unique', 1010: 'mixture',
          1315: 'unique'}
GROUPS = {3: (279, 280, 1500), 2: (280, 1500)}


def release(views):
    prev, (base, other, raw, full, mask) = m.release(views)
    order = d.f.p.order(d.t.z.agreement(raw), d.t.z.agreement(full))
    if prev != 27 or order[26] != 18:
        raise ValueError('unexpected ordering')
    return 18, (base, other, raw, full, mask | (q.cube.WIRE == 18))


def ends(data, i):
    base, _, raw, full, mask = data
    if (mask.shape != (80,) or mask.dtype != bool or mask.sum() != 62
            or not np.array_equal(mask[d.c.ORDER[::2]], mask[d.c.ORDER[1::2]])):
        raise ValueError('need 31 free digit pairs')
    return q.cube.endpoints(np.where(mask, raw[i], base[i]),
                            np.where(mask, full[i], base[i]))


def frontier(paths, solve):
    """All feasible pairs and triples. A failed subset excludes every superset."""
    levels = {1: {(i,) for i in paths}}
    stats = {}
    for n in (2, 3, 4):
        levels[n] = set()
        tested = 0
        for ids in combinations(sorted(paths), n):
            if not all(k in levels[n-1] for k in combinations(ids, n-1)):
                continue
            tag, _, _ = solve(ids)
            tested += 1
            if tag == 'unique':
                levels[n].add(ids)
            elif tag != 'excluded':
                raise ValueError('uncertified common subset')
        stats[n] = tested, len(levels[n])
    if levels[4] or not levels[3]:
        raise ValueError('different maximum')
    return levels, stats


def branches(truth, data, pool, levels, leader, found):
    correct = {i: q.build(data, i, truth, pool, ends) for i, in levels[1]}
    for n, indices in GROUPS.items():
        for i in indices:
            for other in found[i]:
                challenge = q.build(data, i, other, [leader], ends)
                for ids in sorted(levels[n]):
                    tag, value = q.strict(data, [correct[j] for j in ids]+[challenge],
                                          truth, ids, endpoints=ends)
                    if tag == 'excluded':
                        q.confirm(data, truth, ids, other, leader, value, ends, i)
                    yield (ids, i, other), tag, value


def audit(truth, choices, views, solve):
    digit, data, possible, checks = m.bounds(truth, choices, views, solve,
                                              expand=release, endpoints=ends)
    access = m.paired(truth, choices, data, possible, endpoints=ends)
    leader, found = m.challengers(choices, data, endpoints=ends)
    if (digit != 18 or access != ACCESS or any(t not in ('direct', 'alternative') for t, _ in checks.values())
            or {i: len(set(c)) for i, c in found.items()} != {279: 4, 280: 4, 1500: 2}
            or any(leader in c or len(c) != len(set(c)) for c in found.values())):
        raise ValueError('unexpected access or challenger set')
    pool = sorted(set().union(*(v.keys() for v in choices.values()))-{truth})
    paths = {i: ends(data, i) for i, tag in access.items() if tag == 'unique'}
    levels, stats = frontier(paths, lambda ids: q.joint.optimize(truth, {i: paths[i] for i in ids}, pool))
    yield data, leader, found, levels, stats
    yield from branches(truth, data, pool, levels, leader, found)


def remaining(levels, found, rows):
    """Get all residual branches, rejecting missing, repeated or inconclusive results."""
    expected = {(ids, i, w) for n, indices in GROUPS.items()
                for ids in levels[n] for i in indices for w in found[i]}
    if not expected or len(rows) != len(expected) or {k for k, _, _ in rows} != expected:
        raise ValueError('incomplete challenge coverage')
    residual = []
    for (ids, i, v), tag, value in rows:
        if tag == 'witness' and i == 280:
            residual.append((ids, i, v, value))
        elif tag != 'excluded':
            raise ValueError('unresolved challenge')
    return residual


def finish(truth, choices, data, leader, residual):
    # Adaptive choice from the surviving leader votes. Rebuild all alternatives
    # on it, including any that failed to appear in the observed witnesses.
    owner, others = m.challengers(choices, data, endpoints=ends, indices=(366,))
    if owner != leader or len(others[366]) != 1:
        raise ValueError('changed fourth vote')
    w, = others[366]
    pool = sorted(set().union(*(v.keys() for v in choices.values()))-{truth})
    correct = {i: q.build(data, i, truth, pool, ends) for i, t in ACCESS.items() if t == 'unique'}
    add = q.build(data, 366, w, [leader], ends)
    for ids, i, v, weights in residual:
        first = q.build(data, i, v, [leader], ends)
        blocks = [correct[j] for j in ids]+[first, add]
        tag, proof = q.strict(data, blocks, truth, ids, endpoints=ends)
        if tag != 'excluded':
            raise ValueError('fourth vote not guaranteed')
        q.confirm(data, truth, ids, v, leader, proof, ends, i, extra=(366, w))
        yield len(ids), len(proof)


def report(root, truth, choices, views, solve=None):
    if solve is None:
        solve = lambda x: d.c.vote.winners(root/'vote', x)
    scan = audit(truth, choices, views, solve)
    data, leader, found, levels, stats = next(scan)
    rows = list(scan)
    residual = remaining(levels, found, rows)
    proofs = list(finish(truth, choices, data, leader, residual))
    if (stats != {2: (21, 11), 3: (5, 5), 4: (0, 0)} or len(rows) != 116
            or Counter(n for n, _ in proofs) != {3: 4, 2: 9}):
        raise ValueError('changed frontier or evidence')
    print('Frontier', stats, 'first exclusions', len(rows)-len(proofs),
          'joint exclusions', len(proofs), 'maximum', 3)


if __name__ == '__main__':
    with TemporaryDirectory() as tmp:
        d.reproduce(Path(tmp), report)
