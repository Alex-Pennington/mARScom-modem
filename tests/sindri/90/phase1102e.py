# SPDX-License-Identifier: GPL-3.0-or-later
"""Determine how much of a short block a drifting final line must see."""
from pathlib import Path
import sys

import cancel1102d as d
from scope1102b import require

# First reach leaving no zero-cost event and no event of cost at most one.
BREAKS = {'150S': (11, 15), '300S': (19, 21), '600S': (23, 30)}


def profile(positions):
    """Return the minimum cost and earliest witness for each partial reach."""
    rows = {}
    for reach in range(1, 36):
        costs = [tuple(sum(p//20 < reach-2 for p in row) for row in step)
                 for step in positions]
        dp = d.minima(costs)
        low = min(n for n, _ in dp)
        rows[reach] = low, next(bits for n, bits in dp if n == low)
    return rows


def thresholds(rows):
    require(set(rows) == set(range(1, 36)), 'missing reach')
    values = [rows[i][0] for i in range(1, 36)]
    require(values[:2] == [0, 0] and sorted(values) == values and values[-1] >= 2,
            'incomplete or nonmonotone costs')
    return tuple(next(i for i in range(1, 36) if rows[i][0] > limit) for limit in (0, 1))


def fixture(cc, mode, reach):
    lines = (108 if mode == '600S' else 144)-reach
    return mode, lines*cc.block_bytes(mode), 173, True


def compare(cc, rc, probe, mode, reach, bits):
    case = fixture(cc, mode, reach)
    _, size, bias, _ = case
    off, lines, width, block, span, _, positions = d.layout(cc, probe, case)
    require(span == reach and width == 36 and rc.TAIL == 2, 'wrong phase')
    budget = (lines if mode == '600S' else cc.eom_blocks(mode, size))*36-1
    require(budget//lines == 35 and budget >= (block+1)*36, 'wrong budget')
    tests = [('exact', (), 0), ('event', bits, None)]
    trials = []
    for name, changes, _, pos in d.encode(probe, case, off, tests):
        claim = bytearray((101*i+bias) % 256 for i in range(size))
        for bit in changes:
            q, r = divmod(off+bit, 8)
            claim[q] ^= 1 << r
        frames = [p//40 for p in pos]
        require(all(block <= f//36 <= block+1 for f in frames), 'nonlocal event')
        local = [(p//40 % 36)*20+p % 40 for p in pos if p//40//36 == block]
        require(local == d.moved(positions, changes), 'encoder disagrees')
        used = sum(f < lines*35 and f % 35 < 33 for f in frames)
        require(used == sum(p//20 < reach-2 for p in local), 'unexpected carry')
        d.replay(cc, rc, case, lines, 35, budget, claim, frames, used < 2)
        if changes and used < 2:
            d.replay(cc, rc, case, lines, 35, budget, claim, frames, True, success=False)
        reject, counted = d.b.physical_windows(rc, mode[:-1], budget, frames)
        require(reject == bool(changes), 'physical control')
        trials.append((used, counted))
    require(trials[0] == (0, 0), 'changed reference')
    return trials[1]


EXPECTED = {
    ('150S', 11): ((0, 120), (6, 120)), ('150S', 15): ((1, 45), (2, 45)),
    ('300S', 19): ((0, 20), (1, 20)), ('300S', 21): ((1, 37), (2, 37)),
    ('600S', 23): ((0, 63), (3, 63)), ('600S', 30): ((1, 9), (2, 9)),
}


def aligned(cc, rc, probe):
    """Control with a different budget and no EOM. No partial-block assumption."""
    for mode in ('600S', '600L'):
        case = (mode, cc.block_bytes(mode)*6, 173, False)
        offset, lines, width, _, _, cost, _ = d.layout(cc, probe, case)
        last = len(cost)-1
        tests = [('exact', (), 0), ('previous', (last-1,), 3), ('last', (last,), 2)]
        for name, bits, predicted, pos in d.encode(probe, case, offset, tests):
            claim = bytearray((101*i+173) % 256 for i in range(case[1]))
            for bit in bits:
                claim[(offset+bit)//8] ^= 1 << ((offset+bit) % 8)
            frames = [p//40 for p in pos]
            used = sum(f < lines*width and f % width < width-2 for f in frames)
            require(used == predicted, 'different aligned count')
            real = name == 'exact' or (name == 'last' and mode == '600L')
            d.replay(cc, rc, case, lines, width, lines*width, claim, frames, real)
            if bits and real:
                d.replay(cc, rc, case, lines, width, lines*width, claim, frames, True, success=False)
            print(mode, name, used, real)


def audit(cc, rc, probe):
    results = {}
    for mode, expected in BREAKS.items():
        positions = d.layout(cc, probe, fixture(cc, mode, 10))[-1]
        rows = profile(positions)
        require(thresholds(rows) == expected, 'different transition')
        for limit, high in enumerate(expected):
            n, bits = rows[high-1]
            require(n == limit, 'skipped level')
            left, right = [compare(cc, rc, probe, mode, r, bits) for r in (high-1, high)]
            require(left[0] == n and right[0] >= rows[high][0] > limit, 'wrong transition')
            print(mode, high, bits, left, right, flush=True)
            results[mode, high] = left, right
    require(results == EXPECTED, "different control counts")
    aligned(cc, rc, probe)
    return results


if __name__ == '__main__':
    check, reencode = d.b.load(Path(sys.argv[1]))
    audit(check, reencode, str(Path(sys.argv[2]).resolve()))
