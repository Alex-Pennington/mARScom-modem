# SPDX-License-Identifier: GPL-3.0-or-later
"""Intersect the common truth triple with necessary wrong-leader defeats."""
from collections import Counter
from itertools import combinations
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
from scipy.optimize import linprog

import joint604jj as joint
import floor604jk as f

cube = joint.cube


def build(views, i, word, rivals, endpoints=joint.j.endpoints):
    a, b = endpoints(views, i)
    if not rivals or word in rivals:
        raise ValueError('missing or self comparison')
    delta = cube.signs(rivals)-cube.signs([word])[0]
    x, y = cube.affine(a, b, delta)
    return a, b, delta, x, y, i, word, rivals


def strict(data, blocks, truth, ids, limit=24, endpoints=joint.j.endpoints):
    """Negative decision only by integer dual. Positive only on the full triple."""
    blocks = list(blocks)
    for _ in range(limit):
        raw = np.vstack([x for a, b, d, x, y, *_ in blocks])
        full = np.vstack([y for a, b, d, x, y, *_ in blocks])
        scale = float(max(abs(raw).sum(axis=1).max(), abs(full).sum(axis=1).max()))
        if not scale:
            return 'open', None
        matrix = np.column_stack(((full-raw)/scale, -np.ones(len(raw))))
        lp = linprog([0.]*40+[1.], matrix, -raw.sum(axis=1)/scale,
                     bounds=[(0., 1.)]*40+[(None, None)], method='highs')
        if not lp.success:
            break
        if lp.fun > 0:
            rows = ((a, b, d, i, word, v)
                    for a, b, delta, _, _, i, word, rivals in blocks
                    for d, v in zip(delta, rivals, strict=True))
            proof, dual = [], []
            for price, (a, b, d, i, word, v) in zip(lp.ineqlin.marginals, rows, strict=True):
                weight = int(round(-price*2**40))
                if weight > 0:
                    dual.append((weight, a, b, d))
                    proof.append((weight, i, word, v))
            if dual and joint.exclusion(dual):
                return 'excluded', proof
        weights = [int(round(w*cube.DEN)) for w in lp.x[:-1]]
        if any(sum(int(s)*v for s, v in zip(delta[0], cube.combine(a, b, weights), strict=True)) >= 0
               for a, b, delta, *_ in blocks[len(ids):] if len(delta) == 1):
            break
        added = False
        for i in ids:
            a, b = endpoints(data, i)
            winner, count = joint.j.d.t.reach.checked(cube.combine(a, b, weights))
            if winner != truth:
                blocks.append(build(data, i, truth, [winner], endpoints))
                added = True
            elif count != 1:
                return 'open', None
        if not added:
            return 'witness', weights
    return 'open', None


def conditions(truth, choices, views, records):
    f.check(records)
    _, _, leader = joint.j.d.c.vote.tally([(next(iter(group)), 1) for group in choices.values()])
    if any(v != leader for i, v, tag, r in records):
        raise ValueError('changed leader')
    pool = sorted(set().union(*(g.keys() for g in choices.values()))-{truth})
    correct = {i: build(views, i, truth, pool) for i, tag in joint.j.EXPECTED if tag == 'unique'}
    wrong = {i: [build(views, i, v, [leader]) for v, margin in rivals if margin < 0]
             for i, _, tag, rivals in records if tag == 'alternative'}
    return correct, wrong


def first(truth, views, correct, wrong):
    for ids in combinations(correct, 3):
        for k, block in enumerate(wrong[279]):
            tag, value = strict(views, [correct[i] for i in ids]+[block], truth, ids)
            yield ids, k, tag, value


def wire(word):
    """Scalar circular encoder, transmitted bit order."""
    if not 0 <= word < (1 << 40):
        raise ValueError('invalid word')
    bits = [int(x) for x in format(word, '040b')]
    out = [0]*80
    for i in range(40):
        state = sum(bits[(i+6-k) % 40] << k for k in range(7))
        for j, tap in enumerate([109, 79]):
            out[11*(2*i+j) % 80] = 1-2*((state & tap).bit_count() % 2)
    return out


def confirm(views, truth, ids, challenger, leader, proof, endpoints=joint.j.endpoints, challenged=279, *, extra=None):
    """Recompute signed differences in wire order without solver matrices."""
    challenges = [(challenged, challenger)]
    if extra is not None:
        challenges.append(extra)
    confirm_many(views, truth, ids, leader, proof, endpoints, challenges)


def confirm_many(views, truth, ids, leader, proof, endpoints, challenges):
    """Independently replay one or more simultaneous strict displacements."""
    requires = dict(challenges)
    if not proof or len(set(ids)) != len(ids) or not ids or not requires:
        raise ValueError('invalid condition')
    if (len(requires) != len(challenges) or leader in requires.values()
            or set(ids).intersection(requires)):
        raise ValueError('duplicate or invalid challenge')
    lo, hi = [0]*40, [0]*40
    for weight, i, preferred, rival in proof:
        if type(weight) is not int or weight <= 0 or preferred == rival:
            raise ValueError('invalid proof term')
        if i in requires:
            if (preferred, rival) != (requires[i], leader):
                raise ValueError('reversed challenger')
        elif i not in ids or preferred != truth:
            raise ValueError('different triple')
        a, b = endpoints(views, i)
        u, v = wire(preferred), wire(rival)
        for j in range(80):
            k = (51*j) % 80
            lo[j//2] += weight*(v[j]-u[j])*a[k]
            hi[j//2] += weight*(v[j]-u[j])*b[k]
    if sum(map(min, lo, hi)) <= 0:
        raise ValueError('no strict exclusion')


def audit(truth, choices, views, records):
    correct, wrong = conditions(truth, choices, views, records)
    if len(correct) != 6 or len(wrong[279]) != 2:
        raise ValueError('missing constraints')
    seen, sizes = set(), Counter()
    for ids, k, status, proof in first(truth, views, correct, wrong):
        if status != 'excluded':
            raise ValueError('surviving or inconclusive branch')
        *_, challenger, rivals = wrong[279][k]
        [leader] = rivals
        confirm(views, truth, ids, challenger, leader, proof)
        seen.add((ids, challenger))
        sizes[len(proof)] += 1
    if len(seen) != 40:
        raise ValueError('incomplete branch coverage')
    return sizes


def report(root, truth, choices, views):
    records = list(f.measure(truth, choices, views,
                            lambda data: joint.j.d.c.vote.winners(root/'vote', data)))
    print('Exclusions', audit(truth, choices, views, records))


if __name__ == '__main__':
    with TemporaryDirectory() as tmp:
        joint.j.d.reproduce(Path(tmp), report)
