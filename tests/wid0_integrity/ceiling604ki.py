# SPDX-License-Identifier: GPL-3.0-or-later
"""Bound and classify the maximum correct tally after release 31."""
from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory

import bound604kb as b
import release604kh as h


def cross_check(paths, cuts, known, high, witness):
    if high != 9 or witness is not None:
        raise ValueError('open ceiling or witness requiring full ranking')
    groups = sorted(b.survivors(paths, cuts, 9))
    if any(len(a) != 9 for a in groups) or not set(known) <= set(groups):
        raise ValueError('lost witness or upper bound mismatch')
    return groups


def classify(data, truth, cuts, solve):
    paths, known = h.k.PATHS, h.k.w.SETS

    def step(ids):
        tag, z = solve(ids)
        if tag == 'excluded':
            return b.reduce_proof(data, truth, ids, z, endpoints=h.ends), None
        if tag == 'witness':
            return [], z
        raise ValueError('unresolved correct set')

    high, witness, log, added = b.search(paths, 9, cuts, step, 256)
    upper = cuts + added
    groups = cross_check(paths, upper, known, high, witness)
    if (len(cuts), len(log), len(added), len(set(upper)), len(groups)) != (33, 124, 209, 242, 162):
        raise ValueError('different search coverage')
    extra = []
    direct = 0
    for ids in groups:
        if ids in known or any(set(c) <= set(ids) for c in extra):
            continue
        supports, weights = step(ids)
        if weights is not None:
            raise ValueError('new maximum set requiring full ranking')
        extra.extend(supports)
        direct += 1
    final = upper + extra
    if (direct != 47 or len(extra) != 51
            or cross_check(paths, final, known, high, None) != sorted(known)
            or Counter(map(len, b.survivors(paths, final, 8))) != {8: 120, 9: 2}):
        raise ValueError('changed final census')
    print('Ceiling', high, 'trials', len(log), 'initial nines', len(groups),
          'direct', direct, 'by containment', len(groups)-len(known)-direct)
    return final


def prepare(root, truth, choices, views):
    data, cuts, solve, leader = h.prepare(root, truth, choices, views)
    final = classify(data, truth, cuts, solve)
    return data, final, solve, leader


def report(root, truth, choices, views):
    prepare(root, truth, choices, views)


if __name__ == '__main__':
    with TemporaryDirectory() as tmp:
        h.s.d.reproduce(Path(tmp), report)
