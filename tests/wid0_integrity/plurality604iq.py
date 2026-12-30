# SPDX-License-Identifier: GPL-3.0-or-later
"""Frozen view switch and truth-blind recurrence on stored training paths."""
from collections import Counter
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

import numpy as np
from interval604io import closed, depth, paired
from splice604ip import masks


def build(exe):
    # Use only the pre-main definitions. Leave the 604im source and observer intact.
    source = Path(depth.__file__).with_suffix('.cpp').read_text()
    prefix, _ = source.split('int main() {')
    driver = Path(__file__).with_suffix('.inc').read_text()
    subprocess.run(['g++', '-std=c++17', '-Wall', '-Wextra', '-O3', '-x', 'c++',
                    '-', '-o', exe], input=prefix+driver, text=True, check=True)


def winners(exe, rows):
    lines = []
    for row in rows:
        if len(row) % 2 or not 12 <= len(row) <= 80:
            raise ValueError('invalid observation length')
        lines.append(' '.join(map(str, [len(row)//2, *depth.integers(row)])))
    p = subprocess.run([exe], input='\n'.join(lines)+'\n', text=True, capture_output=True,
                       check=True, timeout=180)
    results = [tuple(map(int, s.split())) for s in p.stdout.splitlines()]
    if len(results) != len(lines) or any(k < 1 for w, k in results):
        raise ValueError('incomplete winners')
    return results


def tally(rows):
    if len(rows) != 1536 or any(k != 1 for _, k in rows):
        raise ValueError('incomplete or tied trellis')
    votes = Counter(w for w, _ in rows)
    states = {}
    for i, (w, _) in enumerate(rows):
        states.setdefault(w, set()).add(i//24)
    high = max(votes.values())
    leaders = [w for w, n in votes.items() if n == high]
    choice = leaders[0] if len(leaders) == 1 and len(states[leaders[0]]) > 1 else None
    return votes, states, choice


def evaluate(rows, truth):
    votes, states, choice = tally(rows)
    high = max(votes.values())
    return (len(votes), votes[truth], len(states.get(truth, ())),
            1+sum(n > votes[truth] for n in votes.values()),
            sum(n == votes[truth] for n in votes.values()),
            high, tuple(sorted((w ^ truth).bit_count() for w, n in votes.items() if n == high)),
            choice == truth)


def switched(full, raw):
    if full.shape != raw.shape or full.shape != (1536, 80):
        raise ValueError('incomplete scores')
    return np.where(masks()[39+23], raw, full)


def dominance(views, truth):
    if len(views) != 3 or any(len(x) != 1536 for x in views):
        raise ValueError('unaligned views')
    counts = [Counter(x) for x in views]
    options = set().union(*counts)-{truth}
    eligible = [w for w in options if all(c[w] > c[truth] for c in counts)]
    return tuple(c[truth] for c in counts), len(eligible)


def strata(views, truth):
    """Does one fixed rival cover every positive rank and state count?"""
    by_rank, by_state = [], []
    for view in views:
        if len(view) != 1536:
            raise ValueError('missing paths')
        by_rank.extend(Counter(view[j::24]) for j in range(24))
        by_state.extend(Counter(view[i:i+24]) for i in range(0, 1536, 24))

    def cover(groups):
        support = [c for c in groups if c[truth]]
        if not support:
            raise ValueError('no target support')
        # Counts are nonnegative at every omitted coordinate.
        matches = [w for w in support[0] if w != truth and
                   all(c[w] >= c[truth] for c in support)]
        return len(matches), sum(all(c[w] > c[truth] for c in support) for w in matches)
    return cover(by_rank), cover(by_state), cover(by_rank+by_state)


STRATA = {(40126412, 8): ((4, 1), (2, 1), (2, 1)),
          (40126433, 5): ((1, 1), (0, 0), (0, 0))}


def impact(out, log, choices):
    from marker604hz import first_marker, errors
    ref, arms, stages = depth.ib.hy.released(out, log)
    state, payload = arms[0][:2]
    stock = b''.join(bytes.fromhex(v[9]) for v in stages[:state[4]])
    if not state[2] or first_marker(stock) != state[3] or state[3] != len(ref)*8:
        raise ValueError('wrong stock endpoint')
    buf = bytearray(stock)
    for i, pick in choices.items():
        if i < 0 or 5*i+5 > len(ref):
            raise ValueError('partial word')
        if pick is not None:
            buf[5*i:5*i+5] = pick.to_bytes(5, 'big')
    return errors(payload, ref), errors(buf[:len(ref)], ref), first_marker(buf) == state[3]


def measure(seed, out, log, compute):
    results, choices = {}, {}
    for word, truth, pool, delta, cwin, full, rwin, raw in paired(seed, out, log):
        data = switched(full, raw)
        rows = compute(word, data)
        votes, states, choice = tally(rows)
        choices[word] = choice
        # Independent forward tracebacks at both ends and at two fixed states.
        for i in (0, 19*24+20, 50*24+4, 1535):
            if closed(depth.integers(data[i]))[1:] != tuple(rows[i]):
                raise ValueError('different exact winner')
        views = cwin, rwin, [w for w, _ in rows]
        joint = dominance(views, truth)
        if strata(views, truth) != STRATA.get((seed, word), ((0, 0),)*3):
            raise ValueError('changed marginal recurrence')
        results[word] = (evaluate(rows, truth), joint, len(states.get(choice, ())))
    return results, impact(out, log, choices)


EXPECTED = {
    40126412: ({8: ((268, 2, 2, 83, 41, 204, (28,), False), ((0, 1, 2), 11), 59)},
               (17, 28, True)),
    40126433: ({2: ((84, 968, 64, 1, 1, 968, (0,), True), ((1038, 1068, 968), 0), 64),
                5: ((307, 75, 32, 4, 1, 374, (20,), False), ((82, 46, 75), 1), 64)},
               (63, 40, True)),
    4803671: ({6: ((53, 1084, 64, 1, 1, 1084, (0,), True), ((1076, 1129, 1084), 0), 64)},
              (0, 0, True)),
    4909157: ({3: ((81, 337, 63, 2, 1, 489, (23,), False), ((369, 858, 337), 0), 64)},
              (0, 23, True))}


if __name__ == '__main__':
    with TemporaryDirectory() as tmp:
        d = Path(tmp)
        depth.build(d/'trace')
        build(d/'vote')
        seen = {}
        for args in depth.ib.inputs():
            seed = int(args[0])
            if seed in depth.SEEDS:
                if seed in seen:
                    raise ValueError('duplicate fixture')
                out, log, seen[seed] = depth.ib.hy.paired(d/'trace', args, d/'wave')
                result = measure(seed, out, log, lambda w, data: winners(d/'vote', data))
                if result != EXPECTED[seed]:
                    raise ValueError('changed plurality evidence')
                print('Plurality', seed, result)
        if set(seen) != set(depth.SEEDS) or len(set(seen.values())) != len(seen):
            raise ValueError('incomplete or repeated signals')
