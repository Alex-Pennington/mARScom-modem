# SPDX-License-Identifier: GPL-3.0-or-later
"""One 40-digit mask applied unchanged across the 64 x 24 training paths."""
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np

import companion604iv as c
import couple604ix as x


def shared(target, raw, full):
    table, _ = c.totals(raw, full)
    bits = (1-c.signs([target])[0, c.ORDER])//2
    labels = 2*bits[::2]+bits[1::2]
    selected = table[np.arange(40), labels]
    return selected[:, 1] > selected[:, 0]


def support(target, truth, winners, rows):
    if len(winners) != len(rows) or len(winners) != 1536 or truth == target:
        raise ValueError('wrong inputs')
    hits = {i for i, w in enumerate(winners) if w == target}
    before = {i for i, (w, _) in enumerate(rows) if w == target}
    return (len(hits), len({i//24 for i in hits}), len(hits & before),
            len(hits-before), len(before-hits), sum(w == truth for w in winners))


def verify(exe, winners, values):
    cases = [(w, w, v) for w, v in zip(winners, values, strict=True)]
    if any(r != (0, 1) for r in c.vote.depth.rank(exe, cases)):
        raise ValueError('ambiguous or incorrect maximizer')


def measure(exe, rank, out, log, fetch):
    w, truth, _, _, cw, full, rw, raw = next(c.vote.paired(x.SEED, out, log))
    rows = fetch(w, c.vote.switched(full, raw))
    if w != x.WORD or c.vote.evaluate(rows, truth) != c.vote.EXPECTED[x.SEED][0][w][0]:
        raise ValueError('unexpected list')
    _, _, target = c.vote.tally(rows)
    if target is None or (target ^ truth).bit_count() != 28:
        raise ValueError('different leader')
    mask = shared(target, raw, full)
    data = np.where(mask[x.reach.cube.WIRE], full, raw)
    new = c.vote.winners(exe, data)
    c.vote.tally(new)
    choices = [w for w, _ in new]
    summary = []
    for winners, scores in [(rw, raw), (cw, full), (choices, data)]:
        verify(rank, winners, scores)
        summary.append(support(target, truth, winners, rows))
    return int(mask.sum()), int((mask[1:] != mask[:-1]).sum()), summary


EXPECTED = (26, 14, [(69, 42, 65, 4, 139, 1), (148, 58, 40, 108, 164, 0),
                     (840, 64, 190, 650, 14, 0)])


if __name__ == '__main__':
    with TemporaryDirectory() as tmp:
        root = Path(tmp)
        c.vote.depth.build(root/'trace')
        c.vote.build(root/'vote')
        c.vote.depth.compile_audit(root/'rank')
        args, = [a for a in c.vote.depth.ib.inputs() if int(a[0]) == x.SEED]
        out, log, _ = c.vote.depth.ib.hy.paired(root/'trace', args, root/'wave')
        result = measure(root/'vote', root/'rank', out, log,
                         lambda w, data: c.vote.winners(root/'vote', data))
        if result != EXPECTED or result[2][-1][0] <= x.reach.EXPECTED[x.SEED, x.WORD][0]:
            raise ValueError('shared support changed')
        print('Common', x.SEED, x.WORD, result)
