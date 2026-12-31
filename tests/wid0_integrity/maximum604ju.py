# SPDX-License-Identifier: GPL-3.0-or-later
"""Resolve the remaining upper-bound sets in decreasing order of cardinality."""
from collections import Counter
from itertools import combinations
from pathlib import Path
from tempfile import TemporaryDirectory

import conflict604jt as c

e, q = c.e, c.q


def remaining(paths, conflicts, lower):
    if not 0 < lower <= len(paths) <= 19 or tuple(sorted(set(paths))) != paths:
        raise ValueError('bad paths')
    if any(not k or not set(k) <= set(paths) or len(k) != len(set(k)) for k in conflicts):
        raise ValueError('bad exclusion')
    covered = [frozenset(k) for k in conflicts]
    for n in range(len(paths), lower, -1):
        for ids in combinations(paths, n):
            group = frozenset(ids)
            if not any(k <= group for k in covered):
                yield ids


def finish(targets, solve):
    if (len(targets) > 146 or len(set(targets)) != len(targets)
            or any(len(k) not in (10, 11) or tuple(sorted(set(k))) != k for k in targets)
            or targets != sorted(targets, key=lambda k: (-len(k), k))):
        raise ValueError('unexpected residuals')
    conflicts, trials, pruned = [], Counter(), Counter()
    for ids in targets:
        if any(k.issubset(ids) for k in conflicts):
            pruned[len(ids)] += 1
            continue
        used, witness = solve(ids)
        trials[len(ids)] += 1
        if witness is not None:
            if used:
                raise ValueError('conflicting outcomes')
            return len(ids), trials, pruned, (ids, witness)
        if not used or any(not k or not set(k) <= set(ids) or len(set(k)) != len(k) for k in used):
            raise ValueError('unverified exclusion')
        conflicts.extend(map(frozenset, used))
    return 9, trials, pruned, None


def resolve(truth, choices, data, paths, conflicts, record=None):
    groups = list(remaining(paths, conflicts, 9))
    if Counter(map(len, groups)) != {10: 135, 11: 11}:
        raise ValueError('unexpected starting bound')
    pool = sorted(set().union(*(v.keys() for v in choices.values()))-{truth})
    terms = {p: q.build(data, p, truth, pool, e.ends) for p in paths}

    def solve(ids):
        tag, proof = q.strict(data, [terms[i] for i in ids], truth, ids, endpoints=e.ends)
        if record:
            record(ids, tag, proof)
        if tag == 'excluded':
            return c.restrict(data, truth, ids, proof), None
        if tag == 'witness':
            return None, proof
        raise ValueError('unresolved condition')

    return finish(groups, solve)


def score(truth, leader, data, vote, rank, result):
    ceiling, trials, pruned, win = result
    print('Maximum', ceiling, 'solved', trials, 'pruned', pruned)
    if win:
        ids, w = win
        scores = e.tally(truth, leader, data, ids, w, vote, rank)
        print(ids, scores)
        if scores[0] != ceiling or scores[2] <= scores[0]:
            raise ValueError('inspect unexpected count or potential win')


def complete(data, truth, paths, conflicts, log):
    if len(log) != 14 or any(tag != 'excluded' for _, tag, _ in log):
        raise ValueError('changed follow-up')
    extra = [k for ids, _, w in log for k in c.restrict(data, truth, ids, w)]
    final = conflicts+extra
    if c.census(paths, final, 8) != {9: 81}:
        raise ValueError('different bit census')
    return final


def prepare(root, truth, choices, views, *, saved=None):
    data, paths, leader, conflicts = c.prepare(root, truth, choices, views, saved=saved)
    log = []
    result = resolve(truth, choices, data, paths, conflicts, lambda *a: log.append(a))
    score(truth, leader, data, root/'vote', root/'rank', result)
    if result[:3] != (9, {10: 11, 11: 3}, {10: 124, 11: 8}):
        raise ValueError('changed follow-up counts')
    return data, paths, leader, complete(data, truth, paths, conflicts, log)


def report(root, truth, choices, views):
    prepare(root, truth, choices, views)


if __name__ == '__main__':
    with TemporaryDirectory() as tmp:
        e.s.d.reproduce(Path(tmp), report)
