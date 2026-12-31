# SPDX-License-Identifier: GPL-3.0-or-later
"""Score every one-path extension of a prior maximum on the next nested mask."""
from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np

import guard604jq as g

s, q = g.s, g.q


def add23(prior):
    base, other, raw, full, mask = prior
    if set(q.cube.WIRE[~mask]) != set(s.DIGITS[1:]):
        raise ValueError('unexpected prior')
    return base, other, raw, full, mask | (q.cube.WIRE == 23)


def ends(data, i):
    base, _, raw, full, mask = data
    if (mask.shape != (80,) or mask.dtype != bool or mask.sum() != 66
            or not np.array_equal(mask[s.d.c.ORDER[::2]], mask[s.d.c.ORDER[1::2]])):
        raise ValueError('expected 33 pairs')
    return q.cube.endpoints(np.where(mask, raw[i], base[i]), np.where(mask, full[i], base[i]))


def access(truth, choices, data, solve):
    base, _, raw, full, mask = data
    good = s.d.t.reach.extreme(q.cube.signs([truth])[0], raw, full, True)
    ids = s.eligible(truth, solve(None, good))
    rows = solve(23, np.where(mask, good[ids], base[ids]))
    if len(rows) != len(ids) or any(n != 1 for w, n in rows):
        raise ValueError('incomplete or tied bound')
    possible = {i for i, (w, _) in zip(ids, rows, strict=True) if w == truth}
    checked = s.n.m.paired(truth, choices, data, possible, endpoints=ends)
    return len(possible), tuple(sorted(i for i, tag in checked.items() if tag == 'unique'))


def proposals(old, paths):
    if (len(old) != len(set(old)) or not old or len(paths) != len(set(paths))
            or any(tuple(sorted(set(ids))) != ids or len(ids) != 6 or not set(ids) <= set(paths)
                   for ids in old)):
        raise ValueError('invalid prior sets')
    return sorted({tuple(sorted((*ids, i))) for ids in old for i in paths if i not in ids})


def run(truth, choices, data, groups):
    pool = sorted(set().union(*(v.keys() for v in choices.values()))-{truth})
    points = {i: ends(data, i) for i in set().union(*groups)}
    for ids in groups:
        tag, _, weights = q.joint.optimize(truth, {i: points[i] for i in ids}, pool)
        if tag not in ('unique', 'excluded') or (tag == 'unique') != (weights is not None):
            raise ValueError('unsettled extension')
        yield ids, weights


def tally(truth, leader, data, ids, weights, vote, rank):
    soft = [q.cube.combine(*ends(data, i), weights) for i in range(1536)]
    rows = s.d.c.vote.winners(vote, soft)
    votes, _, _ = s.d.c.vote.tally(rows)
    if (any(rows[i][0] != truth for i in ids)
            or s.d.certify(rank, {i: {w: soft[i]} for i, (w, _) in enumerate(rows)}) != 1536):
        raise ValueError('unverified tally')
    return votes[truth], votes[leader], max(votes.values())


def check(groups, rows):
    if len(set(groups)) != len(groups) or len(rows) != len(groups) or {k for k, _ in rows} != set(groups):
        raise ValueError('incorrect extension coverage')
    accepted = {}
    for ids, w in rows:
        if w is not None:
            if len(w) != 40 or any(type(i) is not int or not 0 <= i <= q.cube.DEN for i in w):
                raise ValueError('invalid weights')
            accepted[ids] = w
    return accepted


def report(root, truth, choices, views):
    prior, levels = g.setup(root, truth, choices, views)
    data = add23(prior)
    count, paths = access(truth, choices, data, lambda _, x: s.d.c.vote.winners(root/'vote', x))
    groups = proposals(levels[6], paths)
    accepted = check(groups, list(run(truth, choices, data, groups)))
    if (count, len(paths), len(groups), len(accepted)) != (36, 19, 83, 18):
        raise ValueError('changed extension counts')
    print('Paths', count, paths, 'feasible', len(accepted), 'of', len(groups))
    leader = s.d.c.vote.tally([(next(iter(choices[i])), 1) for i in range(1536)])[2]
    # One blend may certify several sets. Check the union once.
    merged = {}
    for ids, w in accepted.items():
        merged.setdefault(tuple(w), set()).update(ids)
    checked = {w: tally(truth, leader, data, ids, list(w), root/'vote', root/'rank')
               for w, ids in merged.items()}
    results = [checked[tuple(w)] for w in accepted.values()]
    print('Distinct blends', len(checked))
    print('Truth', Counter(v[0] for v in results))
    print('Ranges', [(min(z), max(z)) for z in zip(*results)])
    if any(a >= max(b, c) for a, b, c in results):
        raise ValueError('inspect possible winning tally')


if __name__ == '__main__':
    with TemporaryDirectory() as tmp:
        s.d.reproduce(Path(tmp), report)
