# SPDX-License-Identifier: GPL-3.0-or-later
"""Audit the maximum census and lower-bound the wrong tally on both regions."""
from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory

import guard604jq as g
import sets604jv as s

m, e, q = s.m, s.e, s.q
WATCH = (366, 288, 279, 819, 845, 1500, 280, 1448, 748)
SETS = (s.KNOWN, s.OTHER)


def difference(paths, scalar, earlier, lower=7):
    retained = set(m.remaining(paths, scalar, lower))
    full = set(m.remaining(paths, scalar+earlier, lower))
    return sorted(retained-full, key=lambda ids: (len(ids), ids))


def replace(need, solve):
    extra = []
    trials = 0
    for ids in need:
        if any(set(k) <= set(ids) for k in extra):
            continue
        used = solve(ids)
        if not used or any(not k or len(k) != len(set(k)) or not set(k) <= set(ids) for k in used):
            raise ValueError('missing scalar exclusion')
        trials += 1
        extra.extend(used)
    return extra, trials


def independent(truth, choices, data, paths, conflicts, replay=None):
    # Only 604js supplied seven-path exclusions. The other retained proofs
    # here are smaller, as checked by the census and count guards below.
    earlier = [k for k in conflicts if len(k) == 7]
    scalar = [k for k in conflicts if len(k) < 7]
    if (len(earlier) != 65 or len(earlier)+len(scalar) != len(conflicts)
            or m.c.census(paths, scalar, 7) != {8: 107, 9: 12}
            or m.c.census(paths, conflicts, 7) != {8: 84, 9: 2}):
        raise ValueError('different conflict inventory')
    need = difference(paths, scalar, earlier)
    pool = sorted(set().union(*(v.keys() for v in choices.values()))-{truth})
    terms = {i: q.build(data, i, truth, pool, e.ends) for i in paths}

    def solve(ids):
        if replay is None:
            tag, proof = q.strict(data, [terms[i] for i in ids], truth, ids, endpoints=e.ends)
        else:
            key, tag, proof = next(replay)
            if tuple(key) != ids:
                raise ValueError('wrong replay key')
        if tag != 'excluded':
            raise ValueError('unsettled replacement')
        return m.c.restrict(data, truth, ids, proof)

    extra, trials = replace(need, solve)
    final = scalar+extra
    if (trials != 13 or m.c.census(paths, final, 7) != {8: 36, 9: 2}
            or any(set(k) <= set(ids) for k in final for ids in SETS)):
        raise ValueError('unexpected independent census')
    print('Additional proofs', trials, 'of', Counter(map(len, need)))
    return final


def obligations(choices, data, leader, found, rows):
    kept = g.survivors(SETS, found, rows, WATCH)
    if ([len(found[i]) for i in WATCH] != [1, 3, 4, 4, 4, 5, 5, 5, 6] or len(kept) != 2
            or set(kept) != {(k, 748, found[748][3]) for k in SETS}):
        raise ValueError('changed losses')
    owner, rivals = e.s.n.m.challengers(choices, data, endpoints=e.ends, indices=(904,))
    if owner != leader or len(rivals[904]) != 8:
        raise ValueError('changed replacement')
    return list(g.obligations(kept, {k: 904 for k in kept}, rivals, WATCH))


def prepare(root, truth, choices, views, *, saved=None):
    data, paths, leader, conflicts = m.prepare(root, truth, choices, views, saved=saved)
    all_terms = s.audit(truth, choices, data, paths, conflicts, leader, root/'vote', root/'rank')
    final = independent(truth, choices, data, paths, all_terms)
    scan = g.probe(truth, choices, data, SETS, WATCH, endpoints=e.ends)
    owner, found = next(scan)
    if owner != leader:
        raise ValueError('changed leader')
    rows = list(scan)
    if saved is not None:
        saved["watched"] = rows
    keys = obligations(choices, data, leader, found, rows)
    g.verify_joint(keys, list(g.joint(truth, choices, data, leader, keys, endpoints=e.ends)))
    print('Maximum sets', len(SETS), 'first checks', len(rows), 'second checks', len(keys))
    return data, paths, leader, final


def report(root, truth, choices, views):
    prepare(root, truth, choices, views)


if __name__ == '__main__':
    with TemporaryDirectory() as tmp:
        e.s.d.reproduce(Path(tmp), report)
