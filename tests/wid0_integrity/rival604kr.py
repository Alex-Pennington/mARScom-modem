# SPDX-License-Identifier: GPL-3.0-or-later
"""Check the original wrong tally in both release-32 maximum regions."""
from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory

import ceiling604kq as ceiling
import rival604kj as j

p, g = ceiling.p, j.g
WATCH, SPARE, NINES = j.WATCH, j.SPARE, j.NINES
COUNTS = (3, 13, 10, 34, 32, 83, 96, 208, 336)


def obligations(found, rows, reserve):
    kept = g.survivors(NINES, found, rows, WATCH)
    if (tuple(len(found[i]) for i in WATCH) != COUNTS or len(rows) != 1630
            or set(kept) != {(a, 748, found[748][6]) for a in NINES}):
        raise ValueError('changed release-32 displacement set')
    keys = j.small.match(WATCH, kept, dict.fromkeys(kept, SPARE), reserve)
    if len(keys) != 852 or len(set(keys)) != 852:
        raise ValueError('incomplete release-32 reserve coverage')
    return keys


def audit(found, rows, reserve, check, score):
    keys = obligations(found, rows, reserve)
    pairs = check(keys)
    g.verify_joint(keys, pairs)
    controls = {}
    for (ids, i, _), tag, z in rows:
        if tag != 'witness':
            continue
        n, original, high, lost = score(ids, z)
        if n != 9 or not n <= original <= high or lost != (i,):
            raise ValueError('witness disagrees with the nine-vote bound')
        controls[NINES.index(ids)] = (n, original, high)
    print('Singles', Counter(t for _, t, _ in rows),
          'pairs', Counter(t for _, t, _ in pairs), 'controls', sorted(controls.items()))
    return controls


def band(lo, hi, scale):
    """Restrict the paired digit to [lo/scale, hi/scale] without rounding."""
    if (any(type(n) is not int for n in (lo, hi, scale))
            or not 0 <= lo <= hi <= scale or scale == 0):
        raise ValueError('invalid weight interval')

    def ends(data, i):
        a, b = p.ends(data, i)

        def point(t, other):
            return [(scale-t)*x+t*y if k == 24 else scale*z
                    for k, x, y, z in zip(p.q.cube.WIRE, a, b, other, strict=True)]
        return point(lo, a), point(hi, b)
    return ends


def fixed(data, truth, choices, leader, ids, challenger, denominator):
    ends = band(1, 1, denominator)
    pool = sorted(set().union(*(v.keys() for v in choices.values())) - {truth})
    terms = [p.q.build(data, i, truth, pool, ends) for i in ids]
    terms.append(p.q.build(data, 748, challenger, [leader], ends))
    return p.q.strict(data, terms, truth, ids, endpoints=ends)


def controls(data, truth, solve, score):
    # Omit the challenge from each negative proof: the correct set itself fails.
    expected = ((873, 974, 1010, 1315), (599,))
    for n, ids in enumerate(NINES):
        tag, proof = solve(ids, 4)
        if tag != 'excluded':
            raise ValueError('quarter control failed')
        support = p.k.c.conflict(data, truth, ids, proof, endpoints=band(1, 4, 4))
        if support != expected[n]:
            raise ValueError('changed upper interval support')
        tag, z = solve(ids, 16)
        if tag != 'witness' or len(z) != 40:
            raise ValueError('missing interior witness')
        # Restore the physical weight before scoring on unrestricted endpoints.
        weights = list(z)
        weights[24] = p.q.cube.DEN // 16
        count, original, high, lost = score(ids, weights)
        if count != 9 or not count <= original <= high or lost != (748,):
            raise ValueError('interior control failed')
        print('Group', n, 'quarter to full excluded by', support,
              'at 1/16', count, original, high)


def identity(prior, current, rows):
    """Compare the example blends separately from the mathematical bound."""
    expected = '4499f98a38b5b846817bed896a9d46fd76f2207fd7b99253c4b49169beec2aff'
    if (len(prior) != 9 or len(current) != 10 or prior[5] != current[6]
            or any(len(z) != 40 or z[24] != 0 for _, tag, z in rows if tag == 'witness')
            or j.witness_digest(rows) != expected):
        raise ValueError('different historical control, compare against 604kj')


def prepare(root, truth, choices, views):
    data, cuts, solve, leader = ceiling.prepare(root, truth, choices, views)
    scan = g.probe(truth, choices, data, NINES, WATCH, endpoints=p.ends)
    owner, found = next(scan)
    other, reserve = p.s.n.m.challengers(choices, data, endpoints=p.ends, indices=(SPARE,))
    if owner != leader or other != leader or leader is None or leader == truth:
        raise ValueError('different reference word')
    rows = list(scan)

    prior = p.h.release(p.k.release(p.k.e.add23(next(p.s.masks(views))[1])))
    old_owner, old = p.s.n.m.challengers(choices, prior, endpoints=p.h.ends, indices=(748,))
    if old_owner != leader:
        raise ValueError('changed prior leader')
    identity(old[748], found[748], rows)

    def score(ids, weights):
        return j.rank_all(truth, leader, data, ids, weights, root/'vote', root/'rank',
                          endpoints=p.ends)

    audit(found, rows, reserve,
          lambda keys: list(g.joint(truth, choices, data, leader, keys, endpoints=p.ends)), score)
    controls(data, truth, lambda ids, d: fixed(data, truth, choices, leader, ids, found[748][6], d),
             score)
    return data, cuts, solve, leader, rows


def report(root, truth, choices, views):
    prepare(root, truth, choices, views)


if __name__ == '__main__':
    with TemporaryDirectory() as tmp:
        p.s.d.reproduce(Path(tmp), report)
