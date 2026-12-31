# SPDX-License-Identifier: GPL-3.0-or-later
"""Single contiguous omissions on exact companion totals, without refitting."""
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np

import companion604iv as c


def local_scores(seed, out, log, fetch):
    for w, truth, _, _, _, full, _, raw in c.vote.paired(seed, out, log):
        rows = fetch(w, c.vote.switched(full, raw))
        if c.vote.evaluate(rows, truth) != c.vote.EXPECTED[seed][0][w][0]:
            raise ValueError('different proposal list')
        words = sorted(c.vote.tally(rows)[0])
        table, scale = c.totals(raw, full)
        bits = (1-c.signs(words)[:, c.ORDER])//2
        labels = 2*bits[:, ::2]+bits[:, 1::2]
        local = table[np.arange(40), labels, 3]
        full_score = c.score(words, table)
        if (not np.array_equal(local.sum(axis=1), full_score[:, 3])
                or c.summarize(words, full_score, truth)[3] != (
                    c.EXPECTED[seed, w][0][3], (c.EXPECTED[seed, w][1][3],))):
            raise ValueError('companion baseline changed')
        target = words.index(truth)
        yield w, local[target]-np.delete(local, target, axis=0), 2*scale


def intervals(delta):
    """Map half-open spans to rank and tie size of the target including itself."""
    if delta.ndim != 2 or not len(delta) or delta.shape[1] < 2:
        raise ValueError('incomplete comparison')
    if any(type(x) is not int for x in delta.flat):
        raise TypeError('use exact differences')
    n = delta.shape[1]
    prefix = np.zeros((len(delta), n+1), dtype=object)
    prefix[:, 1:] = delta.astype(object).cumsum(axis=1)
    for length in range(1, n):
        for start in range(n-length+1):
            stop = start+length
            margin = prefix[:, -1]-prefix[:, stop]+prefix[:, start]
            yield (start, stop), (1+int((margin < 0).sum()), 1+int((margin == 0).sum()))


def measure(delta):
    rows = dict(intervals(delta))
    if len(rows) != 819:
        raise ValueError('wrong span count')
    best = min(rows.values())
    wins = {k for k, v in rows.items() if v == (1, 1)}
    first = min((b-a for a, b in wins), default=None)
    untied = min((r for r, t in rows.values() if t == 1), default=None)
    short = min(r for (a, b), (r, t) in rows.items() if b-a <= 10)
    return (best, len(wins), first, sum(b-a == 1 for a, b in wins), untied, short), wins


# Best (rank, tie size), wins, shortest winning length, single wins, best untied rank, best short rank.
EXPECTED = {(40126412, 8): ((1, 98), 0, None, 0, 6, 26),
            (40126433, 2): ((1, 1), 367, 1, 39, 1, 1),
            (40126433, 5): ((1, 1), 18, 1, 3, 1, 1),
            (4803671, 6): ((1, 1), 339, 1, 40, 1, 1),
            (4909157, 3): ((1, 1), 344, 1, 39, 1, 1)}


def inspect(seed, out, log, fetch, all_wins):
    for w, delta, _ in local_scores(seed, out, log, fetch):
        result, wins = measure(delta)
        if result != EXPECTED[seed, w] or (seed, w) in all_wins:
            raise ValueError('changed ranks or repeated list')
        all_wins[seed, w] = wins
        print('Omit', seed, w, result)


def compare(all_wins):
    if all_wins.keys() != EXPECTED.keys():
        raise ValueError('missing or extra comparisons')
    common = set.intersection(*all_wins.values())
    other = set.intersection(*(wins for key, wins in all_wins.items() if key != (40126412, 8)))
    if common or len(other) != 14 or {a for a, b in other if b-a == 1} != {0, 16, 23}:
        raise ValueError('common spans changed')
    print('Shared', len(common), 'other four', len(other))


if __name__ == '__main__':
    with TemporaryDirectory() as tmp:
        groups = {}
        c.gap.reproduce(Path(tmp), lambda *args: inspect(*args, groups))
        compare(groups)
