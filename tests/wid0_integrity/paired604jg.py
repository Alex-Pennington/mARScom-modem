# SPDX-License-Identifier: GPL-3.0-or-later
"""Capacity five under shared view choices within each transmitted digit."""
from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np

import pair604jf as j

d = j.d


def select(views, i, step):
    base, _, raw, full, exposed = views
    rng = np.random.Generator(np.random.PCG64([604, step, i]))
    bits = rng.integers(0, 2, 40, dtype=np.uint8)
    return np.where(exposed, np.where(bits[j.cube.WIRE], full[i], raw[i]), base[i])


def valid(views, i, values):
    base, _, raw, full, exposed = views
    if values.shape != (80,) or not np.all((values == base[i]) | exposed):
        return False
    order = d.c.ORDER.reshape(40, 2)
    return bool(np.all(((values == raw[i])[order]).all(axis=1)
                       | ((values == full[i])[order]).all(axis=1)))


def allocate(truth, choices, views, proofs, solve, limit=12):
    reserved = {i for i, (tag, _, _) in proofs.items() if tag == 'unique'}
    if sorted((i, p[0]) for i, p in proofs.items()) != j.EXPECTED:
        raise ValueError('different truth set')
    base = views[0]
    # collect() inserts the original agreement choice first. Verify its coordinates.
    groups = {}
    for i, group in choices.items():
        if i in reserved:
            continue
        v = next(iter(group))
        if v == truth or not np.array_equal(group[v], base[i]):
            raise ValueError('unexpected base')
        groups[i] = {v: base[i]}
    if set(groups) != set(range(1536))-reserved:
        raise ValueError('unpaired observations')
    history = []
    tried = 0
    for step in range(limit+1):
        options = {i: set(group) for i, group in groups.items()}
        paired, subset, near = d.match(options, 5)
        history.append((tried, len(set.union(*options.values())), len(paired),
                        len(subset), len(near), len(groups)-len(paired)))
        if not subset or step == limit:
            break
        paths = sorted(subset)
        rows = [select(views, i, step+1) for i in paths]
        results = solve(step+1, rows)
        for i, values, (v, n) in zip(paths, rows, results, strict=True):
            if n != 1 or v == truth:
                raise ValueError('ambiguous win or inconsistent truth maximum')
            groups[i].setdefault(v, values)
        tried = len(paths)
    return history, groups, paired


def verify(rank, truth, views, proofs, groups, paired):
    if j.confirm(rank, truth, views, proofs) != (5, 306):
        raise ValueError('incorrect capacity')
    if (set(groups) != set(range(1536))-{i for i, (tag, _, _) in proofs.items() if tag == 'unique'}
            or not paired.keys() <= groups.keys() or truth in paired.values()):
        raise ValueError('incorrect coverage')
    used = Counter(paired.values())
    if max(used.values(), default=0) > 5:
        raise ValueError('invalid assignment')
    selected = {}
    for i, w in paired.items():
        values = groups[i][w]
        if not valid(views, i, values):
            raise ValueError('split digit or changed frozen bit')
        selected[i] = {w: values}
    return d.certify(rank, selected)+6, len(used), max(used.values(), default=0)


DEFICITS = [989, 648, 496, 385, 284, 212, 177, 133, 99, 78, 58, 44, 31]


def check(history):
    if ([row[-1] for row in history] != DEFICITS
            or sum(row[0] for row in history) != 8508
            or history[-1] != (469, 631, 1499, 506, 95, 31)):
        raise ValueError('unexpected assignment history')


def report(root, truth, choices, views):
    proofs = {}
    j.bounds(truth, choices, views, proofs.__setitem__)
    history, groups, paired = allocate(truth, choices, views, proofs,
                                       lambda step, rows: d.c.vote.winners(root/'vote', rows))
    check(history)
    result = verify(root/'rank', truth, views, proofs, groups, paired)
    if result[0] != 1505 or result[2] != 5:
        raise ValueError('unexpected count')
    print('Paired', history, result)


if __name__ == '__main__':
    with TemporaryDirectory() as tmp:
        d.reproduce(Path(tmp), report)
