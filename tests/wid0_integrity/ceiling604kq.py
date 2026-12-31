# SPDX-License-Identifier: GPL-3.0-or-later
"""Rebuild the release-32 ceiling from exclusions valid on the wider domain."""
from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory

import ceiling604ki as prior
import release604kp as p

b, k, h = prior.b, p.k, p.h


def transfer(data, truth, records, cuts):
    """Retest original terms before reducing them. Never import old reduced sets."""
    fresh = set(cuts)
    stale = []
    for ids, tag, proof in records:
        if tag != 'excluded':
            raise ValueError('invalid prior outcome')
        try:
            checked = b.reduce_proof(data, truth, ids, proof, endpoints=p.ends)
        except k.c.NonpositiveMargin:
            stale.append(ids)
            continue
        fresh.update(checked)
    return sorted(fresh), stale


def verify(paths, known, cuts):
    # The search budget of zero permits no unverified pruning.
    high, witness, _, added = b.search(paths, 9, cuts, None, 0)
    if added or prior.cross_check(paths, cuts, known, high, witness) != sorted(known):
        raise ValueError('unresolved maximum groups')
    return Counter(map(len, b.survivors(paths, cuts, 8)))


def ceiling(data, truth, records, cuts):
    fresh, stale = transfer(data, truth, records, cuts)
    counts = verify(k.PATHS, k.w.SETS, fresh)
    coverage = sorted((len(a), sum(set(c) <= set(a) for c in fresh)) for a in stale)
    if (len(records) != 171 or len(fresh) != 286 or coverage != [(9, 2), (11, 5)]
            or counts != {8: 124, 9: 2}):
        raise ValueError('changed transfer or enumeration')
    print('Transfer', len(records)-len(stale), 'retired', coverage,
          'distinct conflicts', len(fresh), 'survivors', counts)
    return fresh


def prepare(root, truth, choices, views):
    data, cuts, solve, leader = p.prepare(root, truth, choices, views)
    old = h.release(k.release(k.e.add23(next(h.s.masks(views))[1])))
    source = h.solver(old, truth, choices, k.PATHS)
    records = []

    def capture(ids):
        tag, proof = source(ids)
        records.append((ids, tag, proof))
        return tag, proof

    # The 33 extension conflicts on the larger domain hold on its raw slice too.
    # Generate old proofs there. Only rechecked terms can enter the new ceiling.
    prior.classify(old, truth, cuts, capture)
    fresh = ceiling(data, truth, records, cuts)
    return data, fresh, solve, leader


def report(root, truth, choices, views):
    prepare(root, truth, choices, views)


if __name__ == '__main__':
    with TemporaryDirectory() as tmp:
        h.s.d.reproduce(Path(tmp), report)
