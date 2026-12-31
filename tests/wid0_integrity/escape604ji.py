# SPDX-License-Identifier: GPL-3.0-or-later
"""Outer enumeration and exact per-digit certificates for the four-word bottleneck."""
from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np

import displace604jh as h

cube = h.g.j.cube


def above(values, target, cap=4096):
    """All strictly higher closed paths, or a marked partial list after cap."""
    n = len(values)//2
    if (len(values) != 2*n or not 6 <= n <= 40 or not all(type(v) is int for v in values)
            or type(target) is not int or cap < 1):
        raise ValueError('invalid trellis input')
    if target < -sum(map(abs, values)):
        raise ValueError('target below every possible score')
    transitions = np.arange(128).reshape(64, 2)
    dest = transitions % 64
    signs = np.array([[1-2*((r & tap).bit_count() % 2) for tap in (109, 79)]
                      for r in range(128)], object)
    step = (np.array(values, object).reshape(n, 2) @ signs.T).reshape(n, 64, 2)
    # Columns are required final states. Keep a strict upper bound on
    # unreachable completions below even the minimum possible path score.
    bound = np.full((n+1, 64, 64), -2*sum(map(abs, values))-1, object)
    np.fill_diagonal(bound[n], 0)
    for i in reversed(range(n)):
        bound[i] = (step[i, :, :, None]+bound[i+1, dest]).max(axis=1)
    hits = []
    for start in range(64):
        todo = [(0, start, 0, 0)]
        while todo:
            i, q, score, bits = todo.pop()
            if score+bound[i, q, start] <= target:
                continue
            if i == n:
                if q != start:
                    raise ValueError('unclosed path')
                if len(hits) == cap:
                    return hits, False
                hits.append((score, (start << (n-6)) | (bits >> 6)))
                continue
            for u in (0, 1):
                todo.append((i+1, (2*q+u) % 64, score+step[i, q, u], 2*bits+u))
    return hits, True


def candidates(i, views, original, inside):
    a, b = h.g.j.endpoints(views, i)
    worst = [-v for v in cube.favorable(original, [-x for x in a], [-y for y in b])]

    def score(word):
        return sum(int(s)*v for s, v in zip(cube.signs([word])[0], worst, strict=True))
    hits, complete = above(worst, score(original))
    if len(set(w for _, w in hits)) != len(hits):
        raise ValueError('duplicate emitted word')
    outside = [w for _, w in sorted(hits, reverse=True) if w not in inside]
    return a, b, worst, hits, outside, complete


def certify(a, b, outside, inside, complete):
    counts = Counter()
    for word in outside:
        proof = cube.solve(word, sorted(inside), a, b)
        if proof[0] == 'unresolved':
            counts['unknown'] += 1
            continue
        tag = cube.verify(word, a, b, proof)
        counts[tag] += 1
        if tag == 'unique':
            return 'exit', counts, (word, proof[2])
    return ('blocked' if complete and not counts['unknown'] else 'open'), counts, None


def inspect(groups, views):
    _, subset, inside = h.g.d.match({i: set(row) for i, row in groups.items()}, 5)
    if len(subset) != 31 or len(inside) != 4:
        raise ValueError('different bottleneck')
    for i in sorted(subset):
        original = next(iter(groups[i]))
        a, b, worst, hits, outside, complete = candidates(i, views, original, inside)
        status, counts, proof = certify(a, b, outside, inside, complete)
        yield i, (len(hits), len(outside), complete, status), counts, proof


def combine(rank, truth, views, proofs, groups, records, audit_all=True):
    _, subset, inside = h.g.d.match({i: set(row) for i, row in groups.items()}, 5)
    if len(records) != len(subset) or {r[0] for r in records} != subset:
        raise ValueError('missing or repeated path')
    vectors, audit = {}, []
    options = {i: set(row) for i, row in groups.items()}
    for i, info, _, proof in records:
        if info[-1] == 'exit':
            w, weights = proof
            if w in inside or w == truth or i not in options:
                raise ValueError('not an outside choice')
            a, b = h.g.j.endpoints(views, i)
            data = cube.combine(a, b, weights)
            vectors[i] = (w, data)
            audit.append((w, w, data))
            options[i].add(w)
    if any(v != (0, 1) for v in h.g.d.c.vote.depth.rank(rank, audit)):
        raise ValueError('unverified exit witness')
    paired, left, near = h.g.d.match(options, 5)
    originals = {i: w for i, w in paired.items() if w in groups[i]}
    if any(vectors[i][0] != paired[i] for i in paired.keys()-originals.keys()):
        raise ValueError('missing exit')
    verified, _, _ = h.g.verify(rank, truth, views, proofs, groups, originals)
    n = len(paired)-len(originals)
    counts = Counter(paired.values())
    if audit_all:
        selected = {i: (w, h.g.d.c.vote.depth.integers(groups[i][w]))
                    for i, w in originals.items()}
        for i in paired.keys()-originals.keys():
            selected[i] = vectors[i]
        for i, (tag, _, weights) in proofs.items():
            if tag == 'unique':
                a, b = h.g.j.endpoints(views, i)
                selected[i] = truth, cube.combine(a, b, weights)
        if len(selected) != verified+n:
            raise ValueError('duplicate votes')
        for w, data in selected.values():
            if h.g.d.t.reach.checked(data) != (w, 1):
                raise ValueError('distinct integer implementation disagrees')
    return (len(paired), len(left), len(near), n, verified+n, len(counts), max(counts.values()))


def report(root, truth, choices, views):
    proofs = {}
    h.g.j.bounds(truth, choices, views, proofs.__setitem__)

    def solve(step, rows):
        return h.g.d.c.vote.winners(root/'vote', rows)

    history, groups, _ = h.g.allocate(truth, choices, views, proofs, solve)
    h.g.check(history)
    trials, _ = h.improve(groups, truth, views, solve)
    if trials != h.EXPECTED:
        raise ValueError('different graph')
    records = list(inspect(groups, views))
    denied = [i for i, info, _, _ in records if info[-1] == 'blocked']
    if (denied != [280, 520, 1361, 1500] or not all(info[2] for _, info, _, _ in records)
            or sum(info[0] for _, info, _, _ in records) != 816
            or sum(info[1] for _, info, _, _ in records) != 790
            or sum(info[3] == 'exit' for _, info, _, _ in records) != 27):
        raise ValueError('outside evidence changed')
    result = combine(root/'rank', truth, views, proofs, groups, records)
    if result[:3] != (1530, 0, 0) or result[4] != 1536 or result[6] > 5:
        raise ValueError('incomplete assignment')
    print('Paired exit', denied, result)


if __name__ == '__main__':
    with TemporaryDirectory() as tmp:
        h.g.d.reproduce(Path(tmp), report)
