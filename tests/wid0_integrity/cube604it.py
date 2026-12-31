# SPDX-License-Identifier: GPL-3.0-or-later
"""Test oracle access across per-digit blends. Verify both outcomes with integers."""
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
from scipy.optimize import linprog

import gap604is as gap
from interval604io import closed, endpoints, signs

WIRE = (np.arange(80)*11 % 80)//2
DEN = 1 << 28


def combine(a, b, weights, slots=WIRE):
    if len(weights) != max(slots)+1 or not all(type(w) is int and 0 <= w <= DEN for w in weights):
        raise ValueError('invalid convex mixture')
    return [(DEN-weights[k])*x + weights[k]*y for k, x, y in zip(slots, a, b, strict=True)]


def lower(a, b, delta, slots=WIRE):
    """Minimum rival advantage. Contributions within one digit share a weight."""
    x, y = [0]*(max(slots)+1), [0]*(max(slots)+1)
    for k, u, v, d in zip(slots, a, b, delta, strict=True):
        x[k] += u*int(d)
        y[k] += v*int(d)
    return sum(map(min, x, y))


def affine(a, b, delta, slots=WIRE):
    # Floating-point screening only. Recheck the actual decision separately.
    raw = delta*np.asarray(a, float)
    full = delta*np.asarray(b, float)
    owner = np.eye(max(slots)+1)[slots]
    return raw @ owner, full @ owner


def prove(a, b, delta, weights, slots=WIRE):
    if (len(delta) != len(weights) or not any(weights)
            or not all(type(w) is int and w >= 0 for w in weights)):
        raise ValueError('invalid rival weights')
    idx = [i for i, w in enumerate(weights) if w]
    if any(not np.any(delta[i]) for i in idx):
        raise ValueError('truth cannot be a rival')
    total = [sum(weights[i]*int(delta[i, j]) for i in idx) for j in range(len(a))]
    return lower(a, b, total, slots) > 0


def solve(truth, pool, a, b, slots=WIRE, limit=48):
    """Minimize the maximum rival advantage. No conclusion on an unresolved tie."""
    if not pool or truth in pool or len(set(pool)) != len(pool):
        raise ValueError('wrong rival set')
    scale = max(sum(map(abs, a)), sum(map(abs, b)))
    if not scale:
        raise ValueError('empty observations')
    ref = signs([truth])[0]
    rivals = list(pool)
    delta = signs(rivals)-ref
    raw, full = affine(a, b, delta, slots)
    i = int(np.minimum(raw, full).sum(axis=1).argmax())
    if lower(a, b, delta[i], slots) > 0:
        return 'single', [rivals[i]], [1]
    for _ in range(limit):
        # (full-raw) w - z <= -raw. Minimize z over the unit cube.
        m = raw.shape[1]
        lp = linprog([0.]*m+[1.], np.column_stack(((full-raw)/scale, -np.ones(len(raw)))),
                     -raw.sum(axis=1)/scale, bounds=[(0., 1.)]*m+[(None, None)], method='highs')
        if not lp.success:
            break
        if lp.fun > 0:
            y = [int(round(-v*DEN)) for v in lp.ineqlin.marginals]
            if prove(a, b, delta, y, slots):
                return 'mixture', [w for w, n in zip(rivals, y) if n], [n for n in y if n]
        weights = [int(round(x*DEN)) for x in lp.x[:-1]]
        scores = combine(a, b, weights, slots)
        _, winner, ties = closed(scores)
        if winner == truth:
            if ties == 1:
                return 'unique', [], weights
            break
        if winner in rivals:
            break
        rivals.append(winner)
        extra = signs([winner])-ref
        if lower(a, b, extra[0], slots) > 0:
            return 'single', [winner], [1]
        delta = np.vstack((delta, extra))
        x, y = affine(a, b, extra, slots)
        raw, full = np.vstack((raw, x)), np.vstack((full, y))
    return 'unresolved', [], []


def verify(truth, a, b, proof, slots=WIRE):
    tag, rivals, weights = proof
    if tag == 'unique':
        if rivals or closed(combine(a, b, weights, slots))[1:] != (truth, 1):
            raise ValueError('unverified access')
    elif tag in ('single', 'mixture'):
        if (truth in rivals or len(set(rivals)) != len(rivals) or
                not prove(a, b, signs(rivals)-signs([truth]), weights, slots)):
            raise ValueError('unverified exclusion')
    else:
        raise ValueError('unresolved path')
    return tag


def paths(seed, out, log, fetch):
    for word, truth, pool, _, cw, full, rw, raw in gap.vote.paired(seed, out, log):
        data = gap.vote.switched(full, raw)
        rows = fetch(word, data)
        if gap.vote.evaluate(rows, truth) != gap.vote.EXPECTED[seed][0][word][0]:
            raise ValueError('vote evidence drift')
        chosen = gap.er.choose(rows, truth)
        if tuple(i for i, w in chosen) != gap.er.EXPECTED[seed, word][0]:
            raise ValueError('wrong path order')
        for k, (i, w) in enumerate(chosen):
            a, b = endpoints(raw[i], full[i])
            original = combine(a, b, [DEN]*24+[0]*16)
            if closed(original)[1:] != (w, 1) or (k < 2) != (truth == w):
                raise ValueError('anchor changed')
            yield word, k, truth, pool, a, b


def favorable(word, a, b):
    """Maximize every word-minus-rival gap with independent weights per bit."""
    mask = signs([word])[0]
    return [x if int(s)*(x-y) >= 0 else y for s, x, y in zip(mask, a, b, strict=True)]


# Pairs are the two selected wrong paths. True means a unique correct word.
EXPECTED = {
    (40126412, 8): ((False, False), (False, False)),
    (40126433, 2): ((True, True), (True, True)),
    (40126433, 5): ((False, False), (True, False)),
    (4803671, 6): ((False, False), (False, False)),
    (4909157, 3): ((True, True), (True, True))}


def inspect(seed, out, log, fetch):
    counts = {}
    for word, k, truth, pool, a, b in paths(seed, out, log, fetch):
        if k < 2:
            continue
        proof = solve(truth, pool, a, b)
        ok = verify(truth, a, b, proof) == 'unique'
        best, winner, ties = closed(favorable(truth, a, b))
        if ties != 1:
            raise ValueError('ambiguous independent-bit maximum')
        result = ok, winner == truth
        pair = EXPECTED[seed, word]
        if result != (pair[0][k-2], pair[1][k-2]) or (not ok and proof[0] != 'single'):
            raise ValueError('changed access or certificate')
        counts.setdefault(word, []).append(result)
    if set(counts) != set(gap.vote.depth.ib.EXPECTED[seed]) or any(len(v) != 2 for v in counts.values()):
        raise ValueError('missing path')
    print('Oracle access (digit, bit)', seed, counts)


if __name__ == '__main__':
    with TemporaryDirectory() as tmp:
        gap.reproduce(Path(tmp), inspect)
