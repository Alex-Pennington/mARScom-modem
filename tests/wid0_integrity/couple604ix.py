# SPDX-License-Identifier: GPL-3.0-or-later
"""Construct a lower bound on attainable support with coupled bit choices."""
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np

import reach604iu as reach

vote = reach.vote
SEED, WORD = 40126412, 8


def choose(mask, a, b, slots=reach.cube.WIRE):
    """One choice per pair. Keep raw on an exact tie."""
    if not len(slots) or sorted(slots) != sorted(list(range(len(slots)//2))*2):
        raise ValueError('expected two bits per digit')
    if any(s not in (-1, 1) for s in mask):
        raise ValueError('unexpected sign')
    delta = [0]*(len(slots)//2)
    for j, s, x, y in zip(slots, mask, a, b, strict=True):
        delta[j] += int(s)*(y-x)
    return [delta[j] > 0 for j in slots]


def source(out, log, fetch):
    [(word, truth, pool, _, _, full, _, raw)] = vote.paired(SEED, out, log)
    rows = fetch(word, vote.switched(full, raw))
    if word != WORD or vote.evaluate(rows, truth) != vote.EXPECTED[SEED][0][WORD][0]:
        raise ValueError('unexpected list')
    _, _, target = vote.tally(rows)
    if target is None or (target ^ truth).bit_count() != reach.EXPECTED[SEED, WORD][4]:
        raise ValueError('missing wrong leader')
    return truth, target, raw, full, rows


def extra(target, raw, full, rows):
    vote.tally(rows)
    if raw.shape != full.shape or raw.shape != (len(rows), 80):
        raise ValueError('unpaired evidence')
    mask = reach.signs([target])[0]
    for i, (word, _) in enumerate(rows):
        if word != target:
            a, b = reach.cube.endpoints(raw[i], full[i])
            yield i, np.where(choose(mask, a, b), full[i], raw[i])


def audit(target, rows, paths, results):
    fixed = {i for i, (word, k) in enumerate(rows) if word == target and k == 1}
    if (len(fixed) != reach.EXPECTED[SEED, WORD][2]
            or [i for i, _ in paths] != [i for i in range(len(rows)) if i not in fixed]):
        raise ValueError('lost or repeated path')
    new = set()
    for (i, values), (word, count) in zip(paths, results, strict=True):
        if count != 1:
            raise ValueError('ambiguous extremum')
        if word == target:
            if reach.checked(vote.depth.integers(values)) != (word, 1):
                raise ValueError('unverified extra vote')
            new.add(i)
    return len(fixed), len(new), len(fixed | new), len({i//24 for i in fixed | new})


def reproduce(root, callback):
    vote.depth.build(root/'trace')
    vote.build(root/'vote')
    args, = [args for args in vote.depth.ib.inputs() if int(args[0]) == SEED]
    out, log, _ = vote.depth.ib.hy.paired(root/'trace', args, root/'wave')
    callback(root/'vote', *source(out, log, lambda w, data: vote.winners(root/'vote', data)))


def inspect(exe, truth, target, raw, full, rows):
    paths = list(extra(target, raw, full, rows))
    result = audit(target, rows, paths, vote.winners(exe, [x for _, x in paths]))
    if result != (204, 921, 1125, 64) or result[2] <= reach.EXPECTED[SEED, WORD][0]:
        raise ValueError('support bound changed')
    print('Coupled', SEED, WORD, result)


if __name__ == '__main__':
    with TemporaryDirectory() as tmp:
        reproduce(Path(tmp), inspect)
