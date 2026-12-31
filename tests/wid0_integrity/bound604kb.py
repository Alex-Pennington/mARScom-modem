# SPDX-License-Identifier: GPL-3.0-or-later
"""Maximum common tally after digit 39, with two separate coverage checks."""
from collections import Counter
from itertools import combinations
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np

import nested604ka as k


def reduce_proof(data, truth, ids, proof, *, endpoints=k.ends):
    used = k.c.conflict(data, truth, ids, proof, endpoints=endpoints)
    if len(used) > 8:
        return [used]
    small = []
    for size in range(2, len(used)+1):
        for sub in combinations(used, size):
            if any(set(x) <= set(sub) for x in small):
                continue
            try:
                terms = [r for r in proof if r[1] in sub]
                small.append(k.c.conflict(data, truth, sub, terms, endpoints=endpoints))
            except k.c.NonpositiveMargin:
                pass
    if not small:
        raise ValueError('empty support')
    return small


def search(paths, lower, known, solve, budget):
    """Each surviving set must omit at least one member of each conflict."""
    if (not 0 < lower <= len(paths) <= 26 or tuple(sorted(set(paths))) != paths
            or budget < 0):
        raise ValueError('invalid universe or budget')
    bits = {p: 1 << i for i, p in enumerate(paths)}
    constraints = set()
    frontier = {(1 << len(paths))-1}

    def remove(group):
        if not group or len(set(group)) != len(group) or not set(group) <= set(paths):
            raise ValueError('invalid support')
        cut = sum(bits[p] for p in group)
        if cut in constraints:
            return
        constraints.add(cut)
        bad = {s for s in frontier if s & cut == cut}
        frontier.difference_update(bad)
        frontier.update(s ^ bits[p] for s in bad if s.bit_count() > lower for p in group)

    for group in known:
        remove(group)
    log = []
    added = []
    while frontier:
        best = max(frontier, key=lambda s: (s.bit_count(), -s))
        size = best.bit_count()
        if size <= lower or len(log) == budget:
            return size, None, log, added
        ids = tuple(p for p in paths if best & bits[p])
        used, weights = solve(ids)
        log.append(size)
        if weights is not None:
            if used:
                raise ValueError('conflicting outcomes')
            return size, (ids, weights), log, added
        if not used or any(not set(u) <= set(ids) for u in used):
            raise ValueError('missing or unrelated conflict')
        for group in used:
            remove(group)
            added.append(group)
        if best in frontier:
            raise ValueError('failed to remove trial')
    raise ValueError('lower bound excluded')


def survivors(paths, conflicts, floor):
    """Enumerate from the empty set using tuple order, without bit masks."""
    by_last = {p: [] for p in paths}
    for ids in set(conflicts):
        by_last[max(ids)].append(set(ids)-{max(ids)})

    def visit(chosen, remaining):
        if len(chosen) >= floor:
            yield tuple(sorted(chosen))
        for i, p in enumerate(remaining):
            if len(chosen)+len(remaining)-i < floor:
                break
            if not any(prefix <= chosen for prefix in by_last[p]):
                yield from visit(chosen | {p}, remaining[i+1:])

    yield from visit(set(), paths)


def run(truth, data, paths, conflicts, solve, budget=256):
    def step(ids):
        tag, z = solve(ids)
        if tag == 'excluded':
            return reduce_proof(data, truth, ids, z), None
        if tag == 'witness':
            return [], z
        raise ValueError('unresolved trial')

    high, witness, log, extra = search(paths, 9, conflicts, step, budget)
    all_cuts = conflicts+extra
    if any(set(group) <= set(old) for group in all_cuts for old in k.w.SETS):
        raise ValueError('removed earlier witness')
    counts = Counter(map(len, survivors(paths, all_cuts, 9)))
    if max(counts) != high or counts[9] < 2:
        raise ValueError('bound mismatch')
    print('Trials', Counter(log), 'remaining', counts, flush=True)
    return high, witness, all_cuts


def scalar_screen(truth, choices, prior, data, old, possible):
    """Recheck exclusions on single paths without the cube proof matrix."""
    if (not set(k.BEFORE) <= set(old) <= set(possible) or not set(k.PATHS) <= set(possible)
            or len(old) != 36 or len(possible) != 48):
        raise ValueError('different independent extremes')
    new_blocked = set(possible)-set(k.PATHS)
    old_blocked = set(old)-set(k.BEFORE)
    if old_blocked-new_blocked != {476, 1266}:
        raise ValueError('unexpected newly reachable path')
    pool = sorted(set().union(*(x.keys() for x in choices.values()))-{truth})
    for domain, ends, blocked in [(data, k.ends, new_blocked),
                                  (prior, k.e.ends, old_blocked-new_blocked)]:
        for i in sorted(blocked):
            term = k.q.build(domain, i, truth, pool, ends)
            tag, z = k.q.strict(domain, [term], truth, (i,), endpoints=ends)
            if tag != 'excluded':
                raise ValueError('unresolved individual path')
            k.c.conflict(domain, truth, (i,), z, endpoints=ends)
            if domain is data and i in old_blocked:
                k.c.conflict(prior, truth, (i,), z, endpoints=k.e.ends)
    return len(new_blocked), len(old_blocked)


def prepare(root, truth, choices, views):
    saved = {}
    data, paths, conflicts, solve = k.prepare(root, truth, choices, views, saved=saved)
    prior = k.e.add23(next(k.e.s.masks(views))[1])
    base, _, raw, full, mask = prior
    ids = saved['extreme']
    good = k.e.s.d.t.reach.extreme(k.q.cube.signs([truth])[0], raw, full, True)
    rows = k.e.s.d.c.vote.winners(root/'vote', np.where(mask, good[ids], base[ids]))
    if not all(t == 1 for v, t in rows):
        raise ValueError('tied prior extreme')
    old = {i for i, (v, _) in zip(ids, rows, strict=True) if v == truth}
    print('Scalar checks', scalar_screen(truth, choices, prior, data, old, saved['possible']))
    high, witness, cuts = run(truth, data, paths, conflicts, solve)
    if high != 9 or witness is not None or len(list(survivors(paths, cuts, 9))) != 141:
        raise ValueError('unexpected bound, check any new witness on all paths')
    return data, paths, cuts, solve


def report(root, truth, choices, views):
    prepare(root, truth, choices, views)


if __name__ == '__main__':
    with TemporaryDirectory() as tmp:
        k.e.s.d.reproduce(Path(tmp), report)
