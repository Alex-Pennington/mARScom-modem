# SPDX-License-Identifier: GPL-3.0-or-later
"""Cap each competing word and certify a path assignment or its exact deficit."""
from collections import defaultdict
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import maximum_bipartite_matching

import forced604jc as f

c, t = f.c, f.t
PREFIXES = (0, 18, 22, 24, 25)


def match(options, cap):
    """Return a matching and a subset of paths witnessing the same upper bound."""
    if not options or type(cap) is not int or cap < 1:
        raise ValueError('invalid capacity or empty graph')
    paths = sorted(options)
    words = sorted(set().union(*options.values()))
    slot = {w: cap*j for j, w in enumerate(words)}
    cols, starts = [], [0]
    for i in paths:
        for w in sorted(options[i]):
            cols.extend(range(slot[w], slot[w]+cap))
        starts.append(len(cols))
    graph = csr_matrix((np.ones(len(cols), np.int8), cols, starts),
                       shape=(len(paths), cap*len(words)))
    taken = maximum_bipartite_matching(graph, perm_type='column')
    paired = {i: words[j//cap] for i, j in zip(paths, taken, strict=True) if j >= 0}
    users = defaultdict(set)
    for i, w in paired.items():
        if w not in options[i]:
            raise ValueError('nonexistent choice')
        users[w].add(i)
        if len(users[w]) > cap:
            raise ValueError('capacity exceeded')
    # Follow alternating paths beginning at every unassigned path.
    deficient = set(paths)-paired.keys()
    todo = list(deficient)
    adjacent = set()
    while todo:
        i = todo.pop()
        for w in options[i]:
            if w not in adjacent:
                adjacent.add(w)
                todo.extend(users[w]-deficient)
                deficient.update(users[w])
    # No assignment can cover more than cap * |adjacent| of this subset.
    if (adjacent != set().union(*(options[i] for i in deficient))
            or len(deficient)-cap*len(adjacent) != len(paths)-len(paired)):
        raise ValueError('upper bound differs from assignment')
    return paired, deficient, adjacent


def collect(out, log, fetch):
    seed, word = f.KEY
    [(w, truth, _, _, _, full, _, raw)] = c.vote.paired(seed, out, log)
    base, other, ties = t.endpoints(raw, full)
    rows = fetch('base', base)
    prior = fetch('cut', c.vote.switched(full, raw))
    if (word != w or c.vote.evaluate(prior, truth) != c.vote.EXPECTED[seed][0][w][0]
            or (ties, *t.z.analyze(prior, rows, truth)) != t.z.EXPECTED[f.KEY][1:]):
        raise ValueError('changed baseline')
    _, _, leader = c.vote.tally(rows)
    positions = [i for i, (v, _) in enumerate(rows) if v == leader]
    order = f.p.order(t.z.agreement(raw), t.z.agreement(full))
    if order[24] != 22 or set(order) != set(range(40))-set(t.DIGITS[f.KEY]):
        raise ValueError('different release order')
    wire = t.reach.cube.WIRE
    choices = {i: {v: base[i]} for i, (v, _) in enumerate(rows)}
    for k in PREFIXES:
        free = np.isin(wire, order[:k])
        a, b = np.where(free, raw, base), np.where(free, full, other)
        good = t.reach.extreme(c.signs([truth])[0], a, b, True)
        bad = t.reach.extreme(c.signs([leader])[0], a, b, False)[positions]
        data = np.vstack((good, bad))
        result = fetch(k, data)
        for i, soft, (v, count) in zip([*choices, *positions], data, result, strict=True):
            if count != 1:
                raise ValueError('ambiguous winner')
            choices[i].setdefault(v, soft)
    if f.p.witness(truth, leader, rows, result) != (7, 2, 112):
        raise ValueError('wrong crossing')
    exposed = np.isin(wire, [*t.DIGITS[f.KEY], *order[:25]])
    for i, group in choices.items():
        for soft in group.values():
            if not np.all((soft == base[i]) | (exposed & ((soft == raw[i]) | (soft == full[i])))):
                raise ValueError('choice outside mask')
    return truth, choices, (base, other, raw, full, exposed)


def split(truth, choices):
    reserved = {i for i in choices if truth in choices[i]}
    if len(reserved) != 7 or set(choices) != set(range(1536)):
        raise ValueError('incomplete or wrong reference paths')
    return reserved, {i: set(group) for i, group in choices.items() if i not in reserved}


def certify(rank, choices):
    cases = [(v, v, soft) for group in choices.values() for v, soft in group.items()]
    for offset in range(0, len(cases), 1024):
        r = c.vote.depth.rank(rank, cases[offset:offset+1024])
        if any(pair != (0, 1) for pair in r):
            raise ValueError('unverified choice')
    return len(cases)


def stats(options):
    paired, subset, adjacent = match(options, 6)
    return (len(set.union(*options.values())), sum(map(len, options.values())), len(paired),
            len(subset), len(adjacent), len(options)-len(paired))


EXPECTED = (594, 4709, 1215, 680, 61, 314)


def reproduce(root, callback):
    c.vote.depth.build(root/'trace')
    c.vote.build(root/'vote')
    c.vote.depth.compile_audit(root/'rank')
    args, = [a for a in c.vote.depth.ib.inputs() if int(a[0]) == f.KEY[0]]
    out, log, _ = c.vote.depth.ib.hy.paired(root/'trace', args, root/'wave')
    callback(root, *collect(out, log, lambda k, data: c.vote.winners(root/'vote', data)))


def report(root, truth, choices, views):
    _, options = split(truth, choices)
    result = stats(options)
    if result != EXPECTED or certify(root/'rank', choices) != 4735:
        raise ValueError('assignment evidence changed')
    print('Assignment', f.KEY, result)


if __name__ == '__main__':
    with TemporaryDirectory() as tmp:
        reproduce(Path(tmp), report)
