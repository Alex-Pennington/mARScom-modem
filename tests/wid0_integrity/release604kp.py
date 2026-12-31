# SPDX-License-Identifier: GPL-3.0-or-later
"""Free digit 24 cumulatively and check access and all known nine-vote extensions."""
from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np

import release604kh as h

k, q, s = h.k, h.q, h.s
COUNTS = (3, 13, 34, 32, 83, 96, 208, 426, 336, 580, 10, 856)


def release(prior):
    base, other, raw, full, mask = prior
    free = q.cube.WIRE == 24
    if (tuple(np.flatnonzero(free)) != (19, 48) or s.DIGITS[4] != 24
            or not np.array_equal(mask, ~np.isin(q.cube.WIRE, s.DIGITS[4:]))
            or not np.array_equal(raw[:, free], base[:, free])):
        raise ValueError('digit 24 must nest at raw on both positions')
    return base, other, raw, full, mask | free


def ends(data, i):
    base, _, raw, full, mask = data
    if not np.array_equal(mask, ~np.isin(q.cube.WIRE, s.DIGITS[5:])):
        raise ValueError('expected release 32')
    return q.cube.endpoints(np.where(mask, raw[i], base[i]), np.where(mask, full[i], base[i]))


def access(old, new, checked):
    if (len(old) != 57 or not set(k.PATHS) <= old <= new or new-old != {1291}
            or set(checked) != new or checked[1291] != 'single'
            or Counter(checked.values()) != {'unique': 26, 'single': 25, 'mixture': 7}
            or tuple(sorted(i for i, t in checked.items() if t == 'unique')) != k.PATHS):
        raise ValueError('changed paired access')
    return sorted(new - set(k.PATHS))


def compare(old, new):
    if (set(old) != set(h.WATCH) or set(new) != set(old)
            or any(len(set(old[i])) != len(old[i]) or len(set(new[i])) != len(new[i])
                   or not set(old[i]) < set(new[i]) for i in h.WATCH)
            or tuple(len(old[i]) for i in h.WATCH) != h.COUNTS
            or tuple(len(new[i]) for i in h.WATCH) != COUNTS):
        raise ValueError('changed strict challengers')


def prepare(root, truth, choices, views):
    prior = h.release(k.release(k.e.add23(next(s.masks(views))[1])))
    data = release(prior)
    base, _, raw, full, _ = data
    good = s.d.t.reach.extreme(q.cube.signs([truth])[0], raw, full, True)
    ids = s.eligible(truth, s.d.c.vote.winners(root/'vote', good))

    def extreme(mask):
        rows = s.d.c.vote.winners(root/'vote', np.where(mask, good[ids], base[ids]))
        return h.possible(ids, [(v == truth, n) for v, n in rows])

    old, new = extreme(prior[-1]), extreme(data[-1])
    checked = s.n.m.paired(truth, choices, data, new, endpoints=ends)
    blocked = access(old, new, checked)
    solve = h.solver(data, truth, choices, new, endpoints=ends)
    cuts = h.check(data, truth, blocked, solve, endpoints=ends, count=32)
    leader, previous = s.n.m.challengers(choices, prior, endpoints=h.ends, indices=h.WATCH)
    owner, found = s.n.m.challengers(choices, data, endpoints=ends, indices=h.WATCH)
    if owner == truth or owner != leader or owner is None:
        raise ValueError('wrong leader changed')
    compare(previous, found)
    print('Independent', len(old), len(new), 'paired', len(k.PATHS),
          'excluded extensions', 34, 'supports', len(cuts), 'challengers', COUNTS)
    return data, cuts, solve, owner


def report(root, truth, choices, views):
    prepare(root, truth, choices, views)


if __name__ == '__main__':
    with TemporaryDirectory() as tmp:
        s.d.reproduce(Path(tmp), report)
