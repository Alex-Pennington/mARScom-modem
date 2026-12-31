# SPDX-License-Identifier: GPL-3.0-or-later
"""Can the correct word take a strict lead with nine votes at release 31?"""
from hashlib import sha256
import json
from pathlib import Path
from tempfile import TemporaryDirectory

import ceiling604ki as ceiling
import guard604jq as g
import small604jr as small

h = ceiling.h
NINES = h.k.w.SETS
WATCH = (366, 1500, 748, 279, 288, 845, 1448, 280, 819)
COUNTS = (1, 5, 9, 12, 15, 29, 64, 83, 193)
SPARE = 1052


def obligations(found, rows, reserve):
    kept = g.survivors(NINES, found, rows, WATCH)
    if (tuple(len(found[i]) for i in WATCH) != COUNTS or len(rows) != 822
            or set(kept) != {(a, 748, found[748][5]) for a in NINES}):
        raise ValueError('changed threats to the nine votes')
    keys = small.match(WATCH, kept, dict.fromkeys(kept, SPARE), reserve)
    if len(keys) != 470 or len(set(keys)) != 470:
        raise ValueError('incomplete replacement coverage')
    return keys


def rank_all(truth, leader, data, ids, weights, vote, rank, *, watched=WATCH + (SPARE,),
             endpoints=h.ends):
    actual, original, high, lost = rank_paths(truth, leader, data, weights, vote, rank,
                                               watched=watched, endpoints=endpoints)
    if actual != ids:
        raise ValueError('different correct set')
    return len(actual), original, high, lost


def rank_paths(truth, leader, data, weights, vote, rank, *, watched, endpoints):
    """Require every path to have one winner and check every score independently."""
    soft = [h.q.cube.combine(*endpoints(data, i), weights) for i in range(1536)]
    rows = h.s.d.c.vote.winners(vote, soft)
    counts, _, _ = h.s.d.c.vote.tally(rows)
    actual = tuple(i for i, (v, _) in enumerate(rows) if v == truth)
    if h.s.d.certify(rank, {i: {v: soft[i]} for i, (v, _) in enumerate(rows)}) != 1536:
        raise ValueError('unverified scores')
    lost = tuple(i for i in watched if rows[i][0] != leader)
    return actual, counts[leader], max(counts.values()), lost


def witness_digest(rows):
    pairs = sorted((ids, z) for (ids, _, _), tag, z in rows if tag == 'witness')
    return sha256(json.dumps(pairs, separators=(',', ':')).encode('ascii')).hexdigest()


def audit(found, rows, reserve, check, score):
    keys = obligations(found, rows, reserve)
    g.verify_joint(keys, check(keys))
    controls = {}
    for (a, i, v), tag, weights in rows:
        if tag == 'witness':
            n, original, strongest, lost = score(a, weights)
            if n != 9 or original < 9 or strongest < original or lost != (i,):
                raise ValueError('control or floor mismatch')
            controls[NINES.index(a)] = (n, original, strongest)
    print('Single checks', len(rows), 'joint checks', len(keys), 'controls', sorted(controls.items()))


def prepare(root, truth, choices, views):
    data, cuts, solve, leader = ceiling.prepare(root, truth, choices, views)
    scan = g.probe(truth, choices, data, NINES, WATCH, endpoints=h.ends)
    owner, found = next(scan)
    other, reserve = g.s.n.m.challengers(choices, data, endpoints=h.ends, indices=(SPARE,))
    if owner != leader or other != leader or leader == truth:
        raise ValueError('leader mismatch')
    rows = list(scan)
    audit(found, rows, reserve,
          lambda keys: list(g.joint(truth, choices, data, leader, keys, endpoints=h.ends)),
          lambda a, z: rank_all(truth, leader, data, a, z, root/'vote', root/'rank'))
    print('Nine-vote control digest', witness_digest(rows))
    return data, cuts, solve, leader, rows


def report(root, truth, choices, views):
    prepare(root, truth, choices, views)


if __name__ == '__main__':
    with TemporaryDirectory() as tmp:
        h.s.d.reproduce(Path(tmp), report)
