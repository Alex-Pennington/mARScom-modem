# SPDX-License-Identifier: GPL-3.0-or-later
"""Maximum simultaneous truth access when all paths must share one digit blend."""
from itertools import combinations
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
from scipy.optimize import linprog

import pair604jf as j

cube = j.cube


def exclusion(terms):
    """Strictly positive weighted rival advantage everywhere on one common cube."""
    if not terms:
        raise ValueError('empty certificate')
    left, right = [0]*40, [0]*40
    for weight, a, b, delta in terms:
        if type(weight) is not int or weight <= 0 or not any(delta):
            raise ValueError('invalid rival certificate')
        for k, x, y, s in zip(cube.WIRE, a, b, delta, strict=True):
            left[k] += weight*x*int(s)
            right[k] += weight*y*int(s)
    return sum(map(min, left, right)) > 0


def optimize(truth, inputs, pool, limit=40):
    if not inputs or not pool or truth in pool:
        raise ValueError('missing paths or invalid rivals')
    ref = cube.signs([truth])[0]
    rivals = {i: list(pool) for i in inputs}
    for step in range(limit):
        terms, raw, full = [], [], []
        for i, (a, b) in inputs.items():
            delta = cube.signs(rivals[i])-ref
            terms.extend((a, b, r) for r in delta)
            x, y = cube.affine(a, b, delta)
            raw.append(x)
            full.append(y)
        x, y = np.vstack(raw), np.vstack(full)
        scale = max(max(sum(map(abs, a)), sum(map(abs, b))) for a, b in inputs.values())
        mat = np.column_stack(((y-x)/float(scale), -np.ones(len(x))))
        lp = linprog([0.]*40+[1.], mat, -x.sum(axis=1)/float(scale),
                     bounds=[(0., 1.)]*40+[(None, None)], method='highs')
        if not lp.success:
            break
        if lp.fun > 0:
            factors = [int(round(-v*(1 << 40))) for v in lp.ineqlin.marginals]
            proof = [(k, *row) for k, row in zip(factors, terms, strict=True) if k > 0]
            if proof and exclusion(proof):
                return 'excluded', len(proof), None
        weights = [int(round(w*cube.DEN)) for w in lp.x[:-1]]
        changed, success = False, True
        for i, (a, b) in inputs.items():
            values = cube.combine(a, b, weights)
            word, count = j.d.t.reach.checked(values)
            if word == truth and count == 1:
                continue
            success = False
            if word != truth and word not in rivals[i]:
                rivals[i].append(word)
                changed = True
        if success:
            return 'unique', step+1, weights
        if not changed:
            break
    raise ValueError('uncertified subset')


def measure(truth, choices, views):
    reserved, _ = j.d.split(truth, choices)
    paths = {i: j.endpoints(views, i) for i, tag in j.EXPECTED if tag == 'unique'}
    if reserved != {i for i, _ in j.EXPECTED}:
        raise ValueError('different accessible paths')
    pool = sorted(set().union(*(v.keys() for v in choices.values()))-{truth})
    rejected = 0
    for size in range(len(paths), 0, -1):
        for ids in combinations(paths, size):
            status, n, weights = optimize(truth, {i: paths[i] for i in ids}, pool)
            if status == 'unique':
                return ids, rejected, weights
            rejected += 1
    raise ValueError('lost all six individual witnesses')


def tally(truth, choices, views, ids, weights, solve, rank):
    data = [cube.combine(*j.endpoints(views, i), weights) for i in range(1536)]
    results = solve(data)
    votes, _, leader = j.d.c.vote.tally(results)
    if {i for i, (w, _) in enumerate(results) if w == truth} != set(ids):
        raise ValueError('incorrect simultaneous wins')
    if leader is None:
        raise ValueError('missing leader')
    j.d.certify(rank, {i: {w: data[i]} for i, (w, _) in enumerate(results)})
    return (len(votes), votes[truth], votes[leader], (truth ^ leader).bit_count(),
            1+sum(n > votes[truth] for n in votes.values()),
            sum(w == next(iter(choices[i])) for i, (w, _) in enumerate(results)))


def report(root, truth, choices, views):
    ids, rejected, weights = measure(truth, choices, views)
    if len(ids) != 3 or rejected < 22:
        raise ValueError('different maximum size')
    result = tally(truth, choices, views, ids, weights,
                   lambda data: j.d.c.vote.winners(root/'vote', data), root/'rank')
    print('Joint', ids, rejected, result)


if __name__ == '__main__':
    with TemporaryDirectory() as tmp:
        j.d.reproduce(Path(tmp), report)
