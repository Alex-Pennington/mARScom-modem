# SPDX-License-Identifier: GPL-3.0-or-later
"""Counterfactual one-digit omission on fixed soft evidence, without refitting."""
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
import plurality604iq as vote


def choose(rows, truth):
    counts, _, _ = vote.tally(rows)
    # Ties at the largest wrong count would make the comparison ambiguous.
    top = max(n for w, n in counts.items() if w != truth)
    rival, = [w for w, n in counts.items() if n == top and w != truth]
    selected = []
    for word in (truth, rival):
        idx = [i for i, (w, _) in enumerate(rows) if w == word][:2]
        if len(idx) != 2:
            raise ValueError('insufficient recurrence')
        selected.extend((i, word) for i in idx)
    return selected


def erase(row):
    if len(row) != 80:
        raise ValueError('incomplete score vector')
    digit = (np.arange(80)*11 % 80)//2
    return np.where(digit == np.arange(40)[:, None], 0., row)


def stability(results, target):
    if len(results) != 40 or any(n < 1 for w, n in results):
        raise ValueError('incomplete or invalid omission set')
    return sum(w == target and n == 1 for w, n in results), sum(n > 1 for w, n in results)


def measure(exe, seed, out, log, fetch):
    for word, truth, _, _, cw, full, rw, raw in vote.paired(seed, out, log):
        data = vote.switched(full, raw)
        rows = fetch(word, data)
        if vote.evaluate(rows, truth) != vote.EXPECTED[seed][0][word][0]:
            raise ValueError('different original vote counts')
        selections = choose(rows, truth)
        if any(vote.closed(vote.depth.integers(data[i]))[1:] != (w, 1) for i, w in selections):
            raise ValueError('different anchor')
        cases = np.vstack([erase(data[i]) for i, w in selections])
        wins = vote.winners(exe, cases)
        summary = [stability(wins[k*40:k*40+40], w) for k, (_, w) in enumerate(selections)]
        yield word, tuple(i for i, w in selections), tuple(x for x, _ in summary), sum(n for _, n in summary)


EXPECTED = {
    (40126412, 8): ((476, 1204, 0, 16), (19, 18, 16, 36), 0),
    (40126433, 2): ((1, 2, 17, 27), (38, 33, 34, 29), 0),
    (40126433, 5): ((61, 82, 0, 1), (8, 21, 31, 39), 0),
    (4803671, 6): ((2, 3, 29, 33), (38, 30, 35, 36), 0),
    (4909157, 3): ((1, 4, 0, 2), (30, 35, 31, 17), 0)}


def report(seed, entry):
    word, positions, counts, tied = entry
    if (positions, counts, tied) != EXPECTED[seed, word]:
        raise ValueError('different omission result')
    margin = min(counts[:2])-max(counts[2:])
    print('Retained', seed, word, counts, 'margin', margin, 'ties', tied)


if __name__ == '__main__':
    with TemporaryDirectory() as tmp:
        root = Path(tmp)
        vote.depth.build(root/'trace')
        vote.build(root/'vote')
        seen = {}
        for args in vote.depth.ib.inputs():
            seed = int(args[0])
            if seed not in vote.depth.SEEDS:
                continue
            if seed in seen:
                raise ValueError('duplicate fixture')
            out, log, seen[seed] = vote.depth.ib.hy.paired(root/'trace', args, root/'wave')
            for entry in measure(root/'vote', seed, out, log,
                                 lambda w, data: vote.winners(root/'vote', data)):
                report(seed, entry)
        if set(seen) != set(vote.depth.SEEDS) or len(set(seen.values())) != len(seen):
            raise ValueError('incomplete or repeated signals')
