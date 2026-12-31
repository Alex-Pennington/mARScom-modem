# SPDX-License-Identifier: GPL-3.0-or-later
"""Classify all eight-path conditions, allowing extra correct paths throughout."""
from collections import Counter
from itertools import combinations
from pathlib import Path
from tempfile import TemporaryDirectory

import rival604jw as w

e, g, m, q = w.e, w.g, w.m, w.q
WATCH = w.WATCH[:8]
AT_RISK = (125, 253, 407, 547, 644, 873, 974, 1315)


def earlier(truth, data, paths, accepted, vote):
    """Read each distinct seven-path witness on the complete reachable list."""
    start = {k for ids in w.SETS for k in combinations(ids, 8)}
    observed = {}
    for ids, weights in accepted.items():
        key = tuple(weights)
        if key not in observed:
            soft = [q.cube.combine(*e.ends(data, i), weights) for i in paths]
            rows = e.s.d.c.vote.winners(vote, soft)
            winners = tuple(i for i, (v, n) in zip(paths, rows, strict=True) if v == truth and n == 1)
            if any(n != 1 for _, n in rows) or len(winners) > 9:
                raise ValueError('different earlier witness')
            observed[key] = winners
            start.update(combinations(winners, 8))
        if not set(ids) <= set(observed[key]):
            raise ValueError('required wins missing')
    if len(observed) != 12 or len(start) != 19:
        raise ValueError('different starting coverage')
    return start


def classify(groups, start, solve, *, size=8):
    if (not start <= set(groups) or len(set(groups)) != len(groups)
            or any(len(ids) != size or tuple(sorted(set(ids))) != ids for ids in groups)):
        raise ValueError('bad path census')
    accepted, exclusions = set(start), []
    for ids in groups:
        if ids in start or any(set(k) <= set(ids) for k in exclusions):
            continue
        used = solve(ids)
        if used is None:
            accepted.add(ids)
        elif used and all(k and set(k) <= set(ids) and len(set(k)) == len(k) for k in used):
            exclusions.extend(used)
        else:
            raise ValueError('unsettled set')
    if any(set(k) <= set(ids) for k in exclusions for ids in accepted):
        raise ValueError('exclusion covers witness')
    return sorted(accepted), exclusions


def complete(truth, choices, data, paths, leader, groups, start, size, vote, rank, replay):
    """Check additional conditions against the entire rival pool."""
    pool = sorted(set().union(*(v.keys() for v in choices.values()))-{truth})
    terms = {p: q.build(data, p, truth, pool, e.ends) for p in paths}
    counts = Counter()

    def solve(ids):
        if replay is None:
            tag, z = q.strict(data, [terms[i] for i in ids], truth, ids, endpoints=e.ends)
        else:
            key, tag, z = next(replay)
            if ids != tuple(key):
                raise ValueError('wrong replay key')
        counts[tag] += 1
        if tag == 'excluded':
            return m.c.restrict(data, truth, ids, z)
        if tag != 'witness':
            raise ValueError('unsettled condition')
        scores = e.tally(truth, leader, data, ids, z, vote, rank)
        if scores[0] != size or scores[2] <= size:
            raise ValueError('inspect unexpected tally')
        print(ids, scores)
        return None

    sets, extra = classify(groups, start, solve, size=size)
    if replay is not None and next(replay, None) is not None:
        raise ValueError('unused condition')
    return sets, extra, counts


def inventory(truth, choices, data, paths, leader, final, accepted, vote, rank, replay=None):
    groups = sorted(k for k in m.remaining(paths, final, 7) if len(k) == 8)
    start = earlier(truth, data, paths, accepted, vote)
    sets, extra, counts = complete(truth, choices, data, paths, leader, groups, start, 8,
                                   vote, rank, replay)
    if (len(groups) != 36 or counts != {'excluded': 9, 'witness': 5} or len(sets) != 24
            or m.c.census(paths, final+extra, 6) != {7: 129, 8: 24, 9: 2}):
        raise ValueError('different census')
    return sets, final+extra


def obligations(sets, found, rows, leader, choices, data):
    events = g.survivors(sets, found, rows, WATCH)
    if ([len(found[k]) for k in WATCH] != [1, 3, 4, 4, 4, 5, 5, 5]
            or events != [(AT_RISK, 1448, found[1448][3])]):
        raise ValueError('different residual')
    owner, rivals = e.s.n.m.challengers(choices, data, endpoints=e.ends, indices=(904,))
    if leader != owner or len(rivals[904]) != 8:
        raise ValueError('different replacement')
    return list(g.obligations(events, {events[0]: 904}, rivals, WATCH))


def prepare(root, truth, choices, views):
    saved = {}
    data, paths, leader, final = w.prepare(root, truth, choices, views, saved=saved)
    sets, conflicts = inventory(truth, choices, data, paths, leader, final, saved['sevens'],
                                root/'vote', root/'rank')
    scan = g.probe(truth, choices, data, sets, WATCH, endpoints=e.ends, previous=saved['watched'])
    owner, found = next(scan)
    if leader != owner:
        raise ValueError('different original leader')
    rows = list(scan)
    keys = obligations(sets, found, rows, leader, choices, data)
    g.verify_joint(keys, list(g.joint(truth, choices, data, leader, keys, endpoints=e.ends)))
    print('Sets', len(sets), 'first checks', len(rows), 'joint checks', len(keys))
    return data, paths, leader, sets, conflicts, rows


def report(root, truth, choices, views):
    prepare(root, truth, choices, views)


if __name__ == '__main__':
    with TemporaryDirectory() as tmp:
        e.s.d.reproduce(Path(tmp), report)
