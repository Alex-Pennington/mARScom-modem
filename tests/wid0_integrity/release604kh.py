# SPDX-License-Identifier: GPL-3.0-or-later
"""Release digit 34. Verify reachability and test both previous nine-vote sets."""
from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np

import nested604ka as k

s, q = k.e.s, k.q
NEW = (207, 459, 695, 753, 797, 1039, 1040, 1176, 1439)
WATCH = (366, 1500, 279, 288, 845, 1448, 280, 1052, 819, 904, 748, 296)
COUNTS = (1, 5, 12, 15, 29, 64, 83, 235, 193, 283, 9, 512)


def release(prior):
    base, other, raw, full, mask = prior
    free = q.cube.WIRE == 34
    if (tuple(np.flatnonzero(free)) != (28, 79) or s.DIGITS[3] != 34
            or not np.array_equal(mask, ~np.isin(q.cube.WIRE, s.DIGITS[3:]))
            or not np.array_equal(raw[:, free], base[:, free])):
        raise ValueError('digit 34 must nest at the raw endpoint')
    return base, other, raw, full, mask | free


def ends(data, i):
    base, _, raw, full, mask = data
    if not np.array_equal(mask, ~np.isin(q.cube.WIRE, s.DIGITS[4:])):
        raise ValueError('wrong release')
    return q.cube.endpoints(np.where(mask, raw[i], base[i]), np.where(mask, full[i], base[i]))


def possible(ids, rows):
    if len(ids) != len(rows) or len(set(ids)) != len(ids) or any(n != 1 for _, n in rows):
        raise ValueError('missing or ambiguous extreme')
    return {i for i, (selected, _) in zip(ids, rows, strict=True) if selected}


def access(old, new, checked):
    if (len(old) != 48 or not set(k.PATHS) <= old <= new or tuple(sorted(new-old)) != NEW
            or set(checked) != new or Counter(checked.values()) != {'unique': 26, 'single': 24,
                                                                    'mixture': 7}
            or tuple(sorted(i for i, tag in checked.items() if tag == 'unique')) != k.PATHS):
        raise ValueError('different path access')
    return tuple(sorted(new-set(k.PATHS)))


def solver(data, truth, choices, indices, *, endpoints=ends):
    pool = sorted(set().union(*(v.keys() for v in choices.values()))-{truth})
    terms = {i: q.build(data, i, truth, pool, endpoints) for i in indices}

    def solve(ids):
        return q.strict(data, [terms[i] for i in ids], truth, ids, endpoints=endpoints)
    return solve


def check(data, truth, blocked, solve, *, endpoints=ends, count=31):
    if len(blocked) != count or len(set(blocked)) != count or set(blocked) & set(k.PATHS):
        raise ValueError('bad individual exclusions')
    groups = k.proposals(k.w.SETS, k.PATHS)
    supports = []
    for ids in [(i,) for i in blocked] + groups:
        tag, z = solve(ids)
        if tag != 'excluded':
            raise ValueError('open or new witness requiring a full tally')
        used = k.c.conflict(data, truth, ids, z, endpoints=endpoints)
        if len(ids) > 1:
            if any(set(used) <= set(old) for old in k.w.SETS):
                raise ValueError('lost a known witness')
            supports.append(used)
    if (len(groups) != 34 or len(set(supports)) != 33
            or Counter(map(len, supports)) != {2: 7, 3: 11, 4: 9, 5: 6, 6: 1}):
        raise ValueError('different extension coverage')
    return sorted(set(supports))


def prepare(root, truth, choices, views):
    prior = k.release(k.e.add23(next(s.masks(views))[1]))
    data = release(prior)
    base, _, raw, full, _ = data
    good = s.d.t.reach.extreme(q.cube.signs([truth])[0], raw, full, True)
    ids = s.eligible(truth, s.d.c.vote.winners(root/'vote', good))

    def extreme(mask):
        rows = s.d.c.vote.winners(root/'vote', np.where(mask, good[ids], base[ids]))
        return possible(ids, [(v == truth, n) for v, n in rows])

    old, new = extreme(prior[-1]), extreme(data[-1])
    checked = s.n.m.paired(truth, choices, data, new, endpoints=ends)
    blocked = access(old, new, checked)
    solve = solver(data, truth, choices, new)
    cuts = check(data, truth, blocked, solve)
    owner, rivals = s.n.m.challengers(choices, data, endpoints=ends, indices=WATCH)
    if owner == truth or owner is None or tuple(len(rivals[i]) for i in WATCH) != COUNTS:
        raise ValueError('different wrong leader or challenger counts')
    print('Independent', len(old), len(new), 'paired', len(k.PATHS),
          'blocked', len(blocked), 'extensions', 34, 'supports', len(cuts))
    print('Strict challengers', COUNTS)
    return data, cuts, solve, owner


def report(root, truth, choices, views):
    prepare(root, truth, choices, views)


if __name__ == '__main__':
    with TemporaryDirectory() as tmp:
        s.d.reproduce(Path(tmp), report)
