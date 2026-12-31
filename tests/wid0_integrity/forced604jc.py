# SPDX-License-Identifier: GPL-3.0-or-later
"""Count an unavoidable core of votes for each rival, partitioned by original winner."""
from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np

import prefix604jb as p

c, t = p.c, p.t
KEY = 40126412, 8


def adverse(words, a, b):
    if a.shape != b.shape or a.shape != (len(words), 80) or not len(words):
        raise ValueError('unpaired paths')
    if not np.isfinite([a, b]).all():
        raise ValueError('nonfinite data')
    return np.where(c.signs(words) > 0, np.minimum(a, b), np.maximum(a, b))


def forced(words, results):
    retained = Counter()
    for original, (winner, count) in zip(words, results, strict=True):
        if count != 1:
            raise ValueError('tied minimum')
        if winner == original:
            retained[winner] += 1
    return retained


def measure(exe, out, log, fetch, solve, prior_floor=None):
    seed, w = KEY
    [(word, truth, _, _, _, full, _, raw)] = c.vote.paired(seed, out, log)
    base, other, ties = t.endpoints(raw, full)
    rows = solve(w, base)
    cut = fetch(w, c.vote.switched(full, raw))
    if (word != w or c.vote.evaluate(cut, truth) != c.vote.EXPECTED[seed][0][w][0]
            or (ties, *t.z.analyze(cut, rows, truth)) != t.z.EXPECTED[KEY][1:]):
        raise ValueError('different votes')
    counts, _, leader = c.vote.tally(rows)
    k, last, _, (cap, floor), _ = p.EXPECTED[KEY]
    order = p.order(t.z.agreement(raw), t.z.agreement(full))
    if order[k-1] != last or counts[truth] or leader is None:
        raise ValueError('different prefix or original winners')
    free = np.isin(t.reach.cube.WIRE, order[:k])
    a, b = np.where(free, raw, base), np.where(free, full, other)
    words = [v for v, _ in rows]
    inputs = adverse(words, a, b)
    old = [i for i, v in enumerate(words) if v == leader]
    others = [i for i, v in enumerate(words) if v != leader]
    if prior_floor is None:
        prior_floor = c.vote.winners(exe, inputs[old])
    retained = forced([words[i] for i in old], prior_floor)
    if retained[leader] != floor:
        raise ValueError('previous minimum changed')
    new = c.vote.winners(exe, inputs[others])
    retained.update(forced([words[i] for i in others], new))
    indices = [i for i, (v, n) in zip(others, new, strict=True) if v == words[i]]
    top = max(retained.values())
    strongest = sorted((counts[v], (v ^ truth).bit_count()) for v in retained if retained[v] == top)
    summary = (len(counts), len(others), len(retained), sum(retained.values()),
               sum(n >= cap for n in retained.values()), top, strongest)
    return summary, [(words[i], inputs[i]) for i in indices]


def capacity(paths, ceiling, original):
    """Necessary support diversity even when every truth vote can be kept."""
    if not 1 < ceiling <= paths or original < 0:
        raise ValueError('invalid capacity')
    q = ceiling-1
    need = paths-ceiling
    return (need+q-1)//q, max(0, need-original*q)


EXPECTED = (222, 1361, 3, 4, 0, 2, [(175, 28)])


def report(rank, result, hits):
    if result != EXPECTED or len(hits) != 2 or capacity(1536, 7, result[0]) != (255, 197):
        raise ValueError('unexpected forced support or capacity')
    if any(x != (0, 1) for x in c.vote.depth.rank(rank, [(w, w, a) for w, a in hits])):
        raise ValueError('unverified new minima')
    print('Forced', KEY, result, 'minimum distinct rivals', 255, 'outside original', 197)


if __name__ == '__main__':
    with TemporaryDirectory() as tmp:
        root = Path(tmp)
        c.vote.depth.build(root/'trace')
        c.vote.build(root/'vote')
        c.vote.depth.compile_audit(root/'rank')
        args, = [a for a in c.vote.depth.ib.inputs() if int(a[0]) == KEY[0]]
        out, log, _ = c.vote.depth.ib.hy.paired(root/'trace', args, root/'wave')
        def solve(w, data):
            return c.vote.winners(root/'vote', data)
        report(root/'rank', *measure(root/'vote', out, log, solve, solve))
