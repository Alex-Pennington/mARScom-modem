# SPDX-License-Identifier: GPL-3.0-or-later
"""Release digit 39 after 36 and 23. Test the two previous nine-path sets."""
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np

import rival604jw as w

e, q, c = w.e, w.q, w.m.c
BEFORE = (87, 118, 125, 253, 407, 416, 433, 547, 599, 644, 834, 871, 873, 952,
          974, 1010, 1049, 1077, 1315)
NEW = (476, 530, 621, 1019, 1118, 1204, 1266)
PATHS = tuple(sorted(BEFORE+NEW))


def release(prior):
    base, other, raw, full, mask = prior
    free = q.cube.WIRE == 39
    if (not np.array_equal(mask, ~np.isin(q.cube.WIRE, e.s.DIGITS[2:]))
            or not np.array_equal(full[:, free], base[:, free])):
        raise ValueError('different prior or non-nested endpoint')
    return base, other, raw, full, mask | free


def ends(data, i):
    base, _, raw, full, mask = data
    if mask.shape != (80,) or mask.dtype != bool or mask.sum() != 68:
        raise ValueError('expected 34 paired digits')
    return q.cube.endpoints(np.where(mask, raw[i], base[i]), np.where(mask, full[i], base[i]))


def access(truth, choices, data, solve, *, saved=None):
    base, _, raw, full, mask = data
    good = e.s.d.t.reach.extreme(q.cube.signs([truth])[0], raw, full, True)
    ids = e.s.eligible(truth, solve(None, good))
    rows = solve(39, np.where(mask, good[ids], base[ids]))
    if len(rows) != len(ids) or any(n != 1 for _, n in rows):
        raise ValueError('missing or tied extreme')
    possible = {i for i, (v, _) in zip(ids, rows, strict=True) if v == truth}
    checked = e.s.n.m.paired(truth, choices, data, possible, endpoints=ends)
    paths = tuple(sorted(i for i, t in checked.items() if t == 'unique'))
    if len(possible) != 48 or paths != PATHS:
        raise ValueError('unexpected path access')
    if saved is not None:
        saved.update(extreme=ids, possible=possible)
    return paths


def proposals(sets, paths):
    if (len(sets) != 2 or sets[0] == sets[1] or len(set(paths)) != len(paths)
            or any(len(set(k)) != 9 or len(k) != 9 or not set(k) <= set(paths) for k in sets)):
        raise ValueError('invalid baseline or paths')
    return sorted({tuple(sorted((*k, i))) for k in sets for i in paths if i not in k})


def solver(truth, choices, data, paths):
    pool = sorted(set().union(*(v.keys() for v in choices.values()))-{truth})
    terms = {i: q.build(data, i, truth, pool, ends) for i in paths}

    def solve(ids):
        return q.strict(data, [terms[i] for i in ids], truth, ids, endpoints=ends)
    return solve


def check(truth, data, groups, rows):
    if len(groups) != 34 or len(set(groups)) != 34:
        raise ValueError('different extensions')
    conflicts = []
    for ids, (key, tag, z) in zip(groups, rows, strict=True):
        if ids != tuple(key) or tag != 'excluded':
            raise ValueError('unresolved extension or new witness requiring a full tally')
        used = c.conflict(data, truth, ids, z, endpoints=ends)
        if any(set(used) <= set(old) for old in w.SETS):
            raise ValueError('excluded a known witness')
        conflicts.append(used)
    return sorted(set(conflicts))


def prepare(root, truth, choices, views, *, saved=None):
    data = release(e.add23(next(e.s.masks(views))[1]))
    paths = access(truth, choices, data, lambda _, x: e.s.d.c.vote.winners(root/'vote', x), saved=saved)
    groups = proposals(w.SETS, paths)
    solve = solver(truth, choices, data, paths)
    conflicts = check(truth, data, groups, ((ids, *solve(ids)) for ids in groups))
    print('Individual', len(paths), 'excluded extensions', len(groups), 'supports', len(conflicts))
    return data, paths, conflicts, solve


def report(root, truth, choices, views):
    prepare(root, truth, choices, views)


if __name__ == '__main__':
    with TemporaryDirectory() as tmp:
        e.s.d.reproduce(Path(tmp), report)
