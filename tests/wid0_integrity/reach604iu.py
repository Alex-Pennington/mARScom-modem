# SPDX-License-Identifier: GPL-3.0-or-later
"""Bounds on training-path votes with independent post-demapper soft-bit mixtures."""
from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np

import cube604it as cube
from blend604in import signs

vote = cube.gap.vote


def extreme(mask, raw, full, favor):
    if raw.shape != full.shape or raw.ndim != 2 or raw.shape[1] != len(mask):
        raise ValueError('unaligned views')
    if not np.all(np.isin(mask, [-1, 1])) or not np.isfinite([raw, full]).all():
        raise ValueError('invalid signed input')
    lo, hi = np.minimum(raw, full), np.maximum(raw, full)
    return np.where((mask > 0) == favor, hi, lo)


def evaluate(exe, truth, raw, full, rows):
    votes, states, choice = vote.tally(rows)
    top = max(n for w, n in votes.items() if w != truth)
    leader, = [w for w, n in votes.items() if w != truth and n == top]
    positions = [i for i, (w, _) in enumerate(rows) if w == leader]
    if raw.shape != (len(rows), 80):
        raise ValueError('missing observation')
    best = extreme(signs([truth])[0], raw, full, True)
    worst = extreme(signs([leader])[0], raw, full, False)
    # Only a cut-24 vote for leader can be forced to vote that way for every mixture.
    results = vote.winners(exe, np.vstack((best, worst[positions])))
    if any(ties != 1 for w, ties in results):
        raise ValueError('tied extremum requires separate accounting')
    possible = {i for i, (w, _) in enumerate(results[:len(rows)]) if w == truth}
    forced = {i for i, (w, _) in zip(positions, results[len(rows):], strict=True) if w == leader}
    if possible & forced or any(w == truth and i not in possible for i, (w, _) in enumerate(rows)):
        raise ValueError('extremum inconsistent with fixed switch')
    return leader, possible, forced, results


def checked(values):
    best, winner, count = vote.closed(values)
    if sum(int(s)*v for s, v in zip(signs([winner])[0], values, strict=True)) != best:
        raise ValueError('encoder and trellis scores disagree')
    return winner, count


def measure(exe, seed, out, log, fetch):
    for word, truth, pool, delta, cw, full, rw, raw in vote.paired(seed, out, log):
        rows = fetch(word, vote.switched(full, raw))
        if vote.evaluate(rows, truth) != vote.EXPECTED[seed][0][word][0]:
            raise ValueError('unmatched cut votes')
        leader, possible, forced, results = evaluate(exe, truth, raw, full, rows)
        fixed = cube.gap.er.EXPECTED[seed, word][0]
        if tuple(i in possible for i in fixed) != (True, True)+cube.EXPECTED[seed, word][1]:
            raise ValueError('604it path mismatch')
        # Validate the two extremes on the earlier four anchors in arbitrary precision.
        original = [i for i, (w, _) in enumerate(rows) if w == leader]
        for i in fixed:
            a, b = cube.endpoints(raw[i], full[i])
            if checked(cube.favorable(truth, a, b)) != tuple(results[i]):
                raise ValueError('optimistic maximum mismatch')
            if i in original:
                v = [-s for s in cube.favorable(leader, [-x for x in a], [-x for x in b])]
                if checked(v) != tuple(results[len(rows)+original.index(i)]):
                    raise ValueError('pessimistic maximum mismatch')
        spread = witnesses(truth, rows, results[:len(rows)])
        yield word, (len(possible), len({i//24 for i in possible}), len(original), len(forced),
                     (leader ^ truth).bit_count(), *spread)


def witnesses(truth, baseline, optimistic):
    """Compare two oracle assignments drawn only from already verified winners."""
    if not baseline or len(baseline) != len(optimistic):
        raise ValueError('incomplete assignments')
    if any(k != 1 for rows in (baseline, optimistic) for w, k in rows):
        raise ValueError('ambiguous winner')
    direct = Counter(w for w, _ in optimistic)
    fallback = Counter(x if x == truth else y for (y, _), (x, _) in zip(baseline, optimistic))
    if direct[truth] != fallback[truth]:
        raise ValueError('lost a reachable path')
    return tuple(max((n for w, n in c.items() if w != truth), default=0)
                 for c in (direct, fallback))


EXPECTED = {(40126412, 8): (254, 61, 204, 0, 28, 278, 188),
            (40126433, 2): (1375, 64, 136, 34, 22, 53, 46),
            (40126433, 5): (338, 61, 374, 70, 20, 316, 295),
            (4803671, 6): (1221, 64, 208, 109, 23, 147, 145),
            (4909157, 3): (1251, 64, 489, 49, 23, 162, 131)}


def report(exe, seed, out, log, fetch):
    for word, data in measure(exe, seed, out, log, fetch):
        if data != EXPECTED[seed, word]:
            raise ValueError('unexpected vote bound')
        print('Reach', seed, word, data)


if __name__ == '__main__':
    with TemporaryDirectory() as tmp:
        root = Path(tmp)
        cube.gap.reproduce(root, lambda *args: report(root/'vote', *args))
