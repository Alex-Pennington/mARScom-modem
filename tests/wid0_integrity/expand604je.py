# SPDX-License-Identifier: GPL-3.0-or-later
"""Add witness choices only on the current deficient subset. No receiver calls."""
from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np

import assign604jd as d


def proposal(views, i, step):
    base, _, raw, full, exposed = views
    rng = np.random.Generator(np.random.PCG64([604, step, i]))
    bits = rng.integers(0, 2, 80, dtype=np.uint8)
    return np.where(exposed, np.where(bits, full[i], raw[i]), base[i])


def expand(truth, choices, views, solve):
    reserved, options = d.split(truth, choices)
    if d.stats(options) != d.EXPECTED:
        raise ValueError('unexpected initial graph')
    history = []
    for step in range(1, 13):
        _, subset, _ = d.match(options, 6)
        if not subset:
            break
        paths = sorted(subset)
        values = [proposal(views, i, step) for i in paths]
        results = solve(step, values)
        for i, data, (w, k) in zip(paths, values, results, strict=True):
            if k != 1 or w == truth or i in reserved:
                raise ValueError('ambiguous winner or inconsistent ceiling')
            choices[i].setdefault(w, data)
            options[i].add(w)
        history.append((len(paths), *d.stats(options)))
    return history


def verify(choices, truth, views, rank):
    reserved, options = d.split(truth, choices)
    paired, subset, near = d.match(options, 6)
    selected = {**paired, **dict.fromkeys(reserved, truth)}
    if len(selected) != len(paired)+7:
        raise ValueError('overlapping paths')
    base, _, raw, full, exposed = views
    groups = {}
    for i, w in selected.items():
        soft = choices[i][w]
        if not np.all((soft == base[i]) | (exposed & ((soft == raw[i]) | (soft == full[i])))):
            raise ValueError('outside fixed boundary')
        groups[i] = {w: soft}
    used = Counter(paired.values())
    if (d.certify(rank, groups) != len(selected) or max(used.values()) > 6
            or len(subset)-6*len(near) != 1536-len(selected)):
        raise ValueError('unverified assignment')
    return len(selected), len(used), max(used.values()), len(subset), len(near)


EXPECTED = [(680, 627, 5018, 1327, 604, 67, 202), (604, 652, 5224, 1392, 515, 63, 137),
            (515, 666, 5399, 1447, 436, 59, 82), (436, 680, 5517, 1479, 368, 53, 50),
            (368, 690, 5609, 1506, 413, 65, 23), (413, 697, 5718, 1527, 26, 4, 2),
            (26, 698, 5721, 1529, 0, 0, 0)]


def report(root, truth, choices, views):
    history = expand(truth, choices, views,
                     lambda step, values: d.c.vote.winners(root/'vote', values))
    assigned, used, cap, short, near = verify(choices, truth, views, root/'rank')
    if (history != EXPECTED or (assigned, short, near) != (1536, 0, 0)
            or used < 255 or cap > 6):
        raise ValueError('different assignment evidence')
    print('Expansion', history, assigned, used, cap)


if __name__ == '__main__':
    with TemporaryDirectory() as tmp:
        d.reproduce(Path(tmp), report)
