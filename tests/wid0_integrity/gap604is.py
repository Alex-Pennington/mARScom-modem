# SPDX-License-Identifier: GPL-3.0-or-later
"""Exact gap to the strongest distinct closed word on frozen cut-24 observations."""
from fractions import Fraction
from pathlib import Path
from tempfile import TemporaryDirectory

from blend604in import signs
import erase604ir as er

vote = er.vote


def best_two(values):
    """Keep two distinct prefixes per state for each of the 64 possible starts."""
    n = len(values)//2
    if not 6 <= n <= 40 or 2*n != len(values) or not all(type(x) is int for x in values):
        raise ValueError('expected 6 to 40 pairs of integer soft values')
    parity = [(1-2*((r & 0x6d).bit_count() % 2), 1-2*((r & 0x4f).bit_count() % 2))
              for r in range(128)]
    branches = [[a*x+b*y for a, b in parity] for x, y in zip(values[::2], values[1::2])]
    final = []
    for start in range(64):
        layer = {start: [(0, 0)]}
        for branch in branches:
            nxt = {}
            for q, paths in layer.items():
                for r in (2*q, 2*q+1):
                    bucket = nxt.setdefault(r & 63, [])
                    for cost, prefix in paths:
                        bucket.append((cost+branch[r], prefix*2+(r & 1)))
            for bucket in nxt.values():
                bucket.sort(reverse=True)
                del bucket[2:]
            layer = nxt
        for cost, path in layer[start]:
            final.append((cost, (start << (n-6)) | (path >> 6)))
    return sorted(final, reverse=True)[:2]


def normalized(values, pair):
    scale = sum(map(abs, values))
    (a, x), (b, y) = pair
    if not scale or x == y or a < b:
        raise ValueError('invalid distinct words, scores or normalization')
    return Fraction(a-b, scale)


def selected(seed, out, log, fetch):
    for word, truth, _, _, cw, full, rw, raw in vote.paired(seed, out, log):
        data = vote.switched(full, raw)
        rows = fetch(word, data)
        if vote.evaluate(rows, truth) != vote.EXPECTED[seed][0][word][0]:
            raise ValueError('unexpected choices')
        fixed = er.choose(rows, truth)
        if tuple(i for i, w in fixed) != er.EXPECTED[seed, word][0]:
            raise ValueError('different path order')
        yield word, [(data[i], w) for i, w in fixed]


def analyze(exe, paths):
    if len(paths) != 4:
        raise ValueError('expected four paths')
    gaps, same, check = [], [], []
    for row, winner in paths:
        values = vote.depth.integers(row)
        pair = best_two(values)
        (a, x), (b, y) = pair
        if x != winner or vote.closed(values) != (a, x, 1):
            raise ValueError('first choice drift')
        for (score, _), mask in zip(pair, signs([x, y]), strict=True):
            if sum(int(s)*v for s, v in zip(mask, values, strict=True)) != score:
                raise ValueError('independent score mismatch')
        gaps.append(normalized(values, pair))
        same.append((x >> 34) == (y >> 34))
        check.append((y, x, row))
    # The independent suffix search must find exactly one word outranking each runner-up.
    ranks = vote.depth.rank(exe, check)
    if any(better != 1 or ties < 1 for better, ties in ranks):
        raise ValueError('unverified second place')
    return gaps, same, [n for _, n in ranks]


# Gap in millionths of the absolute sum, rounded only for reproducibility checks.
EXPECTED = {(40126412, 8): (6375, 8714, 11, 16338),
            (40126433, 2): (13009, 13615, 4663, 7154),
            (40126433, 5): (1694, 10243, 19474, 37893),
            (4803671, 6): (16980, 18200, 11286, 16457),
            (4909157, 3): (5326, 5758, 5958, 926)}


def report(seed, word, result):
    gaps, same, ties = result
    rounded = tuple(round(g*10**6) for g in gaps)
    if rounded != EXPECTED[seed, word] or same != [False]*4 or ties != [1]*4:
        raise ValueError('changed score evidence')
    separation = min(gaps[:2])-max(gaps[2:])
    retention = er.EXPECTED[seed, word][1]
    # A single rival path dominating a correct path on both criteria prevents
    # strict class separation by any increasing combination of those criteria.
    dominated = any(gaps[j] >= gaps[i] and retention[j] >= retention[i]
                    for i in range(2) for j in (2, 3))
    print('Gap', seed, word, rounded, 'strict', separation > 0, 'dominated', dominated)
    return separation > 0, dominated


def reproduce(root, callback):
    vote.depth.build(root/'trace')
    vote.build(root/'vote')
    seen = {}
    for args in vote.depth.ib.inputs():
        seed = int(args[0])
        if seed not in vote.depth.SEEDS:
            continue
        if seed in seen:
            raise ValueError('duplicate signal')
        out, log, seen[seed] = vote.depth.ib.hy.paired(root/'trace', args, root/'wave')
        callback(seed, out, log, lambda w, data: vote.winners(root/'vote', data))
    if set(seen) != set(vote.depth.SEEDS) or len(set(seen.values())) != len(seen):
        raise ValueError('missing or repeated signal')


if __name__ == '__main__':
    with TemporaryDirectory() as tmp:
        root = Path(tmp)
        vote.depth.compile_audit(root/'rank')
        def inspect(seed, out, log, fetch):
            for word, paths in selected(seed, out, log, fetch):
                report(seed, word, analyze(root/'rank', paths))
        reproduce(root, inspect)
