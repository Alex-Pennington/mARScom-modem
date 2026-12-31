# SPDX-License-Identifier: GPL-3.0-or-later
"""Check five-vote regions using exact exclusion certificates on their subsets."""
from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory

import sensitivity604jo as s

q = s.q
WATCH = (366, 288, 279, 819, 845)


def probe(truth, choices, data, sets, targets=WATCH, *, endpoints=s.ends, previous=()):
    """Reuse an exclusion only for the same challenge and a superset of its truth terms."""
    leader, found = s.n.m.challengers(choices, data, endpoints=endpoints, indices=targets)
    ids_all = set().union(*sets)
    if (not sets or len(sets) != len(set(sets)) or any(tuple(sorted(set(k))) != k for k in sets)
            or not ids_all or ids_all.intersection(targets) or leader == truth):
        raise ValueError('wrong path sets')
    pool = sorted(set().union(*(v.keys() for v in choices.values()))-{truth})
    correct = {i: q.build(data, i, truth, pool, endpoints) for i in ids_all}
    yield leader, found
    for i in targets:
        for v in found[i]:
            extra = q.build(data, i, v, [leader], endpoints)
            # Never trust a cached status. Replay the proof on the new set below.
            known = [({path for _, path, _, _ in proof if path != i}, proof)
                     for (_, j, w), tag, proof in previous
                     if tag in ('excluded', 'reused') and (i, v) == (j, w)]
            for ids in sorted(sets):
                proof = next((p for used, p in known if used.issubset(ids)), None)
                if proof is None:
                    tag, proof = q.strict(data, [correct[j] for j in ids]+[extra], truth, ids,
                                          endpoints=endpoints)
                    if tag == 'excluded':
                        known.append(({path for _, path, _, _ in proof if path != i}, proof))
                else:
                    tag = 'reused'
                if tag in ('excluded', 'reused'):
                    q.confirm(data, truth, ids, v, leader, proof, endpoints, i)
                yield (ids, i, v), tag, proof


def survivors(sets, found, rows, targets=WATCH):
    if (set(found) != set(targets) or any(len(group) != len(set(group)) for group in found.values())
            or any(len(ids) != len(targets) for ids in sets)):
        raise ValueError('wrong targets')
    want = {(ids, i, v) for ids in sets for i in targets for v in found[i]}
    if not want or len(rows) != len(want) or {key for key, _, _ in rows} != want:
        raise ValueError('branch mismatch')
    kept = []
    for key, tag, _ in rows:
        if tag == 'witness':
            kept.append(key)
        elif tag not in ('excluded', 'reused'):
            raise ValueError('unsettled first condition')
    return kept


def joint(truth, choices, data, leader, keys, *, endpoints=s.ends):
    pool = sorted(set().union(*(v.keys() for v in choices.values()))-{truth})
    correct = {i: q.build(data, i, truth, pool, endpoints) for i in set().union(*(k[0] for k in keys))}
    cache = {}
    for key in keys:
        ids, i, v, j, w = key
        if i == j or i in ids or j in ids or leader in (v, w):
            raise ValueError('invalid simultaneous challenge')
        terms = cache.setdefault((i, v, j, w), [])
        proof = next((p for used, p in terms if used.issubset(ids)), None)
        if proof is None:
            extra = [q.build(data, path, word, [leader], endpoints) for path, word in [(i, v), (j, w)]]
            tag, proof = q.strict(data, [correct[k] for k in ids]+extra, truth, ids, endpoints=endpoints)
            if tag == 'excluded':
                terms.append(({p for _, p, _, _ in proof if p not in (i, j)}, proof))
        else:
            tag = 'reused'
        if tag in ('excluded', 'reused'):
            q.confirm(data, truth, ids, v, leader, proof, endpoints, i, extra=(j, w))
        yield key, tag, proof


def obligations(kept, replacement, rivals, targets=WATCH):
    """If two watched votes cannot both fall, one substitute per event suffices."""
    if set(kept) != set(replacement) or len(kept) != len(set(kept)):
        raise ValueError('missing or repeated replacement')
    for ids, i, v in kept:
        for other, j, w in kept:
            if other == ids and i < j:
                yield ids, i, v, j, w
        j = replacement[ids, i, v]
        if i not in targets or j in targets or j in ids or j not in rivals:
            raise ValueError('invalid replacement')
        if not rivals[j] or len(set(rivals[j])) != len(rivals[j]):
            raise ValueError('invalid challenger list')
        for w in rivals[j]:
            yield ids, i, v, j, w


def verify_joint(keys, rows):
    if len(set(keys)) != len(keys) or len(rows) != len(keys) or {k for k, _, _ in rows} != set(keys):
        raise ValueError('incomplete simultaneous checks')
    if any(t not in ('excluded', 'reused') for _, t, _ in rows):
        raise ValueError('possible simultaneous loss')


def plan(sets, kept):
    # Index the lexicographically ordered sets, not solver return order.
    order = sorted(sets)
    expected = {(32, 819)} | {(j, 845) for j in (24, 25, 26, 27, 28, 32)}
    if len(kept) != 7 or {(order.index(ids), i) for ids, i, v in kept} != expected:
        raise ValueError('different residual conditions')
    special = {(26, 845): 1052, (32, 845): 904}
    return {key: special.get((order.index(key[0]), key[1]), 1500) for key in kept}


def audit(truth, choices, data, sets):
    scan = probe(truth, choices, data, sets)
    leader, found = next(scan)
    rows = list(scan)
    kept = survivors(sets, found, rows)
    if (len(sets) != 33 or [len(found[i]) for i in WATCH] != [1, 3, 4, 4, 4]
            or len(rows) != 528 or len(kept) != 7):
        raise ValueError('changed five-vote evidence')
    replacement = plan(sets, kept)
    owner, rivals = s.n.m.challengers(choices, data, endpoints=s.ends, indices=(1500, 1052, 904))
    if leader != owner or [len(rivals[i]) for i in (1500, 1052, 904)] != [5, 7, 7]:
        raise ValueError('wrong replacement counts')
    keys = list(obligations(kept, replacement, rivals))
    verify_joint(keys, list(joint(truth, choices, data, leader, keys)))
    if len(keys) != 40:
        raise ValueError('incomplete replacements')
    return len(rows)-len(kept), Counter(j for _, _, _, j, _ in keys)


def setup(root, truth, choices, views):
    k, data, _, paths, _, _ = next(s.screen(truth, choices, views,
                                             lambda k, x: s.d.c.vote.winners(root/'vote', x)))
    if k != 36:
        raise ValueError('wrong release')
    levels, tests, witnesses = s.common(truth, choices, data, paths)
    s.verify_front(levels, tests, witnesses)
    return data, levels


def report(root, truth, choices, views):
    data, levels = setup(root, truth, choices, views)
    print('Five votes', audit(truth, choices, data, sorted(levels[5])))


if __name__ == '__main__':
    with TemporaryDirectory() as tmp:
        s.d.reproduce(Path(tmp), report)
