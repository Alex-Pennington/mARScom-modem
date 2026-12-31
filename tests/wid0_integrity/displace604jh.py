# SPDX-License-Identifier: GPL-3.0-or-later
"""Change paired digit choices on paths in a certified deficient subset."""
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np

import paired604jg as g
from couple604ix import choose


def displace(views, i, target):
    a, b = g.j.endpoints(views, i)
    base, _, raw, full, exposed = views
    mask = choose(-g.d.c.signs([target])[0], a, b)
    values = np.where(exposed, np.where(mask, full[i], raw[i]), base[i])
    if not g.valid(views, i, values):
        raise ValueError('changed fixed digit')
    return values


def improve(groups, truth, views, solve):
    tried = {i: set() for i in groups}
    history = []
    for step in range(1, 5):
        paired, subset, near = g.d.match({i: set(row) for i, row in groups.items()}, 5)
        if not subset:
            break
        paths, values = [], []
        for i in sorted(subset):
            # Insertion order: original agreement winner, then first newly seen.
            target = next((v for v in groups[i] if v not in tried[i]), None)
            if target is None:
                continue
            tried[i].add(target)
            paths.append(i)
            values.append(displace(views, i, target))
        if not paths:
            break
        results = solve(step, values)
        for i, data, (v, count) in zip(paths, values, results, strict=True):
            if count != 1 or v == truth:
                raise ValueError('ambiguous winner or inconsistent ceiling')
            groups[i].setdefault(v, data)
        paired, left, words = g.d.match({i: set(row) for i, row in groups.items()}, 5)
        history.append((len(paths), len(paired), len(left), len(words), len(groups)-len(paired)))
    return history, paired


EXPECTED = [(506, 1519, 31, 4, 11), (16, 1519, 31, 4, 11), (2, 1519, 31, 4, 11)]


def report(root, truth, choices, views):
    proofs = {}
    g.j.bounds(truth, choices, views, proofs.__setitem__)
    def solve(step, rows):
        return g.d.c.vote.winners(root/'vote', rows)
    history, groups, _ = g.allocate(truth, choices, views, proofs, solve)
    g.check(history)
    trials, paired = improve(groups, truth, views, solve)
    result = g.verify(root/'rank', truth, views, proofs, groups, paired)
    if trials != EXPECTED or result[0] != 1525 or result[2] != 5:
        raise ValueError('displacement result changed')
    print('Displaced', trials, result)


if __name__ == '__main__':
    with TemporaryDirectory() as tmp:
        g.d.reproduce(Path(tmp), report)
