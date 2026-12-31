# SPDX-License-Identifier: GPL-3.0-or-later
"""Enumerate feasible maximum sets on release 29 without repeating the known witness."""
from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory

import maximum604ju as m

e, q = m.e, m.q
KNOWN = m.c.KNOWN
OTHER = (118, 253, 547, 599, 644, 873, 974, 1049, 1315)


def classify(groups, known, solve):
    if (known not in groups or len(set(groups)) != len(groups)
            or any(len(k) != len(known) or tuple(sorted(set(k))) != k for k in groups)):
        raise ValueError('wrong maximum sets')
    conflicts = []
    for ids in groups:
        if ids == known:
            continue
        if any(k.issubset(ids) for k in conflicts):
            yield ids, 'pruned', None
            continue
        used, w = solve(ids)
        if w is not None:
            if used:
                raise ValueError('conflicting outcomes')
            yield ids, 'witness', w
        elif used and all(k and set(k) <= set(ids) and len(k) == len(set(k)) for k in used):
            if any(set(k) <= set(known) for k in used):
                raise ValueError('conflict covers witness')
            conflicts.extend(map(frozenset, used))
            yield ids, 'excluded', None
        else:
            raise ValueError('unsettled set')


def audit(truth, choices, data, paths, conflicts, leader, vote, rank, record=None):
    groups = list(m.remaining(paths, conflicts, 8))
    if len(groups) != 81:
        raise ValueError('different census')
    pool = sorted(set().union(*(v.keys() for v in choices.values()))-{truth})
    final = list(conflicts)
    terms = {p: q.build(data, p, truth, pool, e.ends) for p in paths}

    def solve(ids):
        tag, proof = q.strict(data, [terms[i] for i in ids], truth, ids, endpoints=e.ends)
        if record:
            record(ids, tag, proof)
        if tag == 'excluded':
            used = m.c.restrict(data, truth, ids, proof)
            final.extend(used)
            return used, None
        if tag == 'witness':
            return None, proof
        raise ValueError('open solver result')

    counts = Counter()
    for ids, tag, w in classify(groups, KNOWN, solve):
        counts[tag] += 1
        if w is not None:
            scores = e.tally(truth, leader, data, ids, w, vote, rank)
            print('New', ids, scores, flush=True)
            if ids != OTHER or scores[0] != 9 or scores[2] <= 9:
                raise ValueError('inspect new tally')
    print('Beyond the known set', counts)
    verify(paths, final, counts)
    return final


def verify(paths, final, counts):
    if counts != {'pruned': 59, 'excluded': 20, 'witness': 1}:
        raise ValueError('changed outcomes')
    if (m.c.census(paths, final, 7) != {8: 84, 9: 2}
            or any(set(k) <= set(ids) for k in final for ids in (KNOWN, OTHER))):
        raise ValueError('inconsistent final census')


def report(root, truth, choices, views):
    data, paths, leader, conflicts = m.prepare(root, truth, choices, views)
    audit(truth, choices, data, paths, conflicts, leader, root/'vote', root/'rank')


if __name__ == '__main__':
    with TemporaryDirectory() as tmp:
        e.s.d.reproduce(Path(tmp), report)
