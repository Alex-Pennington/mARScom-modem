# SPDX-License-Identifier: GPL-3.0-or-later
"""Bound the release-29 maximum by pruning supersets of verified conflicts."""
from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
import extend604js as e

q = e.q
SEED = (125, 253, 407, 547, 644, 873, 1010)
KNOWN = (125, 253, 407, 547, 644, 873, 974, 1010, 1315)


class NonpositiveMargin(ValueError):
    pass


def conflict(data, truth, ids, proof, endpoints=e.ends):
    """Replay a positive integer lower bound independently of LP row indexing."""
    if not proof or len(ids) != len(set(ids)):
        raise ValueError('missing proof or repeated path')
    ref = q.wire(truth)
    low, high = [0]*40, [0]*40
    used = set()
    for weight, path, word, rival in proof:
        if type(weight) is not int or weight <= 0 or path not in ids or word != truth or rival == truth:
            raise ValueError('invalid exclusion')
        used.add(path)
        a, b = endpoints(data, path)
        alt = q.wire(rival)
        for j in range(80):
            k = 51*j % 80
            d = weight*(alt[j]-ref[j])
            low[j//2] += d*int(a[k])
            high[j//2] += d*int(b[k])
    if sum(map(min, low, high)) <= 0:
        raise NonpositiveMargin('no positive margin')
    return tuple(sorted(used))


def search(paths, lower, solve, budget=128):
    """Try a largest remaining set. Delete exactly those containing a certified conflict."""
    if (not 0 < lower <= len(paths) <= 19 or tuple(sorted(set(paths))) != paths
            or not 0 <= budget <= 128):
        raise ValueError('invalid search space')
    bits = {p: 1 << i for i, p in enumerate(paths)}
    live = np.arange(1 << len(paths), dtype=np.uint32)
    size = np.fromiter(map(int.bit_count, range(len(live))), dtype=np.uint8)
    live = live[size > lower]
    proofs = []
    while live.size:
        best = int(live[size[live].argmax()])
        if len(proofs) == budget:
            return lower, best.bit_count(), proofs, None
        ids = tuple(i for i in paths if best & bits[i])
        used, witness = solve(ids)
        if witness is not None:
            if used:
                raise ValueError('contradictory answers')
            return len(ids), len(ids), proofs, (ids, witness)
        if not used or not set(used) <= set(ids) or len(set(used)) != len(used):
            raise ValueError('missing conflict')
        proofs.append(used)
        mask = sum(bits[i] for i in used)
        live = live[(live & mask) != mask]
    return lower, lower, proofs, None


def bound(truth, choices, data, paths, lower, record=None):
    pool = sorted(set().union(*(v.keys() for v in choices.values()))-{truth})
    terms = {i: q.build(data, i, truth, pool, e.ends) for i in paths}

    def solve(ids):
        tag, proof = q.strict(data, [terms[i] for i in ids], truth, ids, endpoints=e.ends)
        if record:
            record(ids, tag, proof)
        if tag == 'excluded':
            return conflict(data, truth, ids, proof), None
        if tag == 'witness':
            return None, proof
        raise ValueError('unresolved condition')

    return search(paths, lower, solve)


def restrict(data, truth, ids, proof):
    """Recheck smaller supports without reoptimizing the positive weights."""
    from itertools import combinations
    used = conflict(data, truth, ids, proof)
    if len(used) > 7:
        return [used]
    short = []
    for k in range(2, len(used)+1):
        for sub in combinations(used, k):
            if any(set(x) <= set(sub) for x in short):
                continue
            terms = [r for r in proof if r[1] in sub]
            try:
                short.append(conflict(data, truth, sub, terms))
            except NonpositiveMargin:
                continue
    if not short:
        raise ValueError('missing reduced proof')
    return short


def census(paths, conflicts, lower):
    """Count remaining sets independently by bit position, including untested subsets."""
    if not 0 < lower < len(paths) <= 19 or len(set(paths)) != len(paths):
        raise ValueError('bad census')
    bits = {p: 1 << i for i, p in enumerate(paths)}
    live = np.ones(1 << len(paths), dtype=bool)
    masks = np.arange(len(live), dtype=np.uint32)
    for used in conflicts:
        if not used or len(set(used)) != len(used) or not set(used) <= set(bits):
            raise ValueError('invalid conflict')
        key = sum(bits[i] for i in used)
        live[(masks & key) == key] = False
    return Counter(n for i in np.flatnonzero(live) if (n := int(i).bit_count()) > lower)


def reduce_log(data, truth, paths, rows, history):
    """Rebuild the first pass from integer certificates and earlier extension exclusions."""
    if len(history) != 128 or any(tag != 'excluded' for _, tag, _ in history):
        raise ValueError('changed search history')
    stream = iter(history)

    def verify(ids):
        actual, _, proof = next(stream)
        if ids != tuple(actual):
            raise ValueError('unexpected search order')
        return conflict(data, truth, ids, proof), None

    lo, hi, proofs, witness = search(paths, 9, verify)
    if (lo, hi, len(proofs), witness) != (9, 12, 128, None):
        raise ValueError('changed first pass')
    short = sorted({k for ids, _, w in history for k in restrict(data, truth, ids, w)})
    prior = [ids for ids, w in rows if w is None]
    if len(prior) != 65:
        raise ValueError('missing earlier exclusions')
    if census(paths, short+prior, 8) != {9: 653, 10: 135, 11: 11}:
        raise ValueError('different nine-path entry count')
    results = [census(paths, k, 9) for k in (proofs, proofs+prior, short, short+prior)]
    print('Conflicts', Counter(map(len, proofs)), 'restricted', Counter(map(len, short)))
    print('Remaining', results)
    if results[-1] != {11: 11, 10: 135}:
        raise ValueError('different unresolved sets')
    return short+prior


def prepare(root, truth, choices, views, *, saved=None):
    prior, levels = e.g.setup(root, truth, choices, views)
    data = e.add23(prior)
    count, paths = e.access(truth, choices, data, lambda _, x: e.s.d.c.vote.winners(root/'vote', x))
    groups = e.proposals(levels[6], paths)
    rows = list(e.run(truth, choices, data, groups))
    accepted = e.check(groups, rows)
    if saved is not None:
        saved["sevens"] = accepted
    if (count, len(paths), len(groups), len(accepted)) != (36, 19, 83, 18):
        raise ValueError('changed input')
    leader = e.s.d.c.vote.tally([(next(iter(choices[i])), 1) for i in range(1536)])[2]
    if e.tally(truth, leader, data, KNOWN, accepted[SEED], root/'vote', root/'rank')[0] != 9:
        raise ValueError('missing lower bound')
    history = []
    _, _, _, win = bound(truth, choices, data, paths, 9, lambda *a: history.append(a))
    if win:
        print('Improved', e.tally(truth, leader, data, *win, root/'vote', root/'rank'))
        raise ValueError('inspect new witness')
    return data, paths, leader, reduce_log(data, truth, paths, rows, history)


def report(root, truth, choices, views):
    prepare(root, truth, choices, views)


if __name__ == '__main__':
    with TemporaryDirectory() as tmp:
        e.s.d.reproduce(Path(tmp), report)
