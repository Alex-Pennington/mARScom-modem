# SPDX-License-Identifier: GPL-3.0-or-later
"""Check changes beginning in the last fully exposed block before a partial one."""
from functools import lru_cache
from pathlib import Path
import sys

import phase1102e as p
from scope1102b import require

d = p.d


def label(reach, frame, more=False):
    """Return zero if ignored, else one bit per counted line from the right."""
    require(0 <= reach <= 35 and 0 <= frame < 72, 'bad frame')
    distance = 35+reach-frame+35*more
    if distance < 0 or distance % 35 < 2:
        return 0
    require(distance < 105, 'earlier counted line')
    return 1 << (distance//35)


def merge(a, b):
    """Up to three lines may spend one mismatch each. Eight means reject."""
    if a == 8 or b == 8 or a & b:
        return 8
    return a | b


def costs(positions, reach, more=False):
    for off in (0, 36):
        for step in positions:
            a, b = 0, 0
            for i in step[0]:
                a = merge(a, label(reach, off+i//20, more))
            for j in step[1]:
                b = merge(b, label(reach, off+j//20, more))
            yield (0, a, b, merge(a, b))


@lru_cache(None)
def arcs(state):
    return tuple((new, u+2*v, bit) for bit in (0, 1)
                 for new, u, v in [d.arc(state, bit)])


def search(rows):
    """Minimize the onset, then number of flips, per state and mask."""
    require(rows and len(rows) % 2 == 0, 'two complete input blocks needed')
    n = len(rows)//2
    active = {}
    for i, cost in enumerate(rows):
        if i < n:
            active.setdefault((0, 0), (i, ()))
        update = {}
        for (state, used), (start, bits) in active.items():
            for new, parity, bit in arcs(state):
                if not bits and not bit:
                    continue
                mask = merge(used, cost[parity])
                if mask == 8:
                    continue
                changes = bits+(i,) if bit else bits
                key = (new, mask)
                old = update.get(key)
                if old is None or (start, len(changes), changes) < (old[0], len(old[1]), old[1]):
                    update[key] = start, changes
        active = update
    return min((bits for _, bits in active.values()), key=lambda b: (b[0], len(b), b), default=None)


def compare(cc, rc, probe, reach, bits):
    lines = 72-reach
    case = ('600S', 45*lines, 229, True)
    off, actual, width, block, span, _, _ = d.layout(cc, probe, case)
    require((lines, 36, reach, 2) == (actual, width, span, rc.TAIL), 'wrong geometry')
    offset = off-360
    budget = 36*lines-1
    require(budget//lines == 35 and bits and bits[0] < 360, 'wrong claim')
    trials = [('exact', (), None), ('across', bits, None), ('first', bits[:1], None)]
    result = []
    for name, changes, _, pos in d.encode(probe, case, offset, trials):
        claim = bytearray((101*i+229) % 256 for i in range(case[1]))
        for bit in changes:
            q, r = divmod(offset+bit, 8)
            claim[q] ^= 1 << r
        frames = [j//40 for j in pos]
        used = d.Counter(f//35 for f in frames if f < 35*lines and f % 35 < 33)
        require(set(used) <= {lines-2, lines-1}, 'unexpected counted line')
        pair = used[lines-2], used[lines-1]
        real = max(pair) < 2
        d.replay(cc, rc, case, lines, 35, budget, claim, frames, real)
        if changes and real:
            d.replay(cc, rc, case, lines, 35, budget, claim, frames, True, success=False)
        reject, count = d.b.physical_windows(rc, case[0][:-1], budget, frames)
        require(reject == bool(changes), 'physical control mismatch')
        result.append((*pair, count))
    require(result[0] == (0, 0, 0), 'different reference')
    return tuple(result[1:])


def aligned(cc, probe):
    """Check the only possible earlier 600L start and follow its nonzero state."""
    for mode, limit in [('600S', 1), ('600L', 2)]:
        case = mode, cc.block_bytes(mode)*4, 229, False
        costs_here = d.layout(cc, probe, case)[5]
        starts = [i for i, (n, _) in enumerate(d.minima(costs_here)) if n <= limit]
        require(starts == ([] if mode == '600S' else [2879]), 'different full block')
        if not starts:
            continue
        active = {d.arc(0, 1)[0]: 0}
        for i, (a, b) in enumerate(costs_here):
            nxt = {}
            for state, n in active.items():
                for new, parity, bit in arcs(state):
                    v = n+(0, a, b, a+b)[parity]
                    if v <= limit:
                        nxt[new] = min(nxt.get(new, limit+1), v)
            active = nxt
            if not active:
                return i+1
    raise ValueError('possible aligned carry')


EXPECTED = {7: ((1, 2, 11), (1, 6, 10)), 8: ((1, 1, 11), (1, 5, 10)),
            11: ((1, 1, 15), (3, 6, 10)), 19: ((1, 1, 31), (4, 4, 10)),
            20: ((2, 3, 31), (5, 4, 10))}


def audit(cc, rc, probe):
    for mode in p.BREAKS:
        pos = d.layout(cc, probe, p.fixture(cc, mode, 10))[-1]
        events = {r: bits for r in range(36) if (bits := search(list(costs(pos, r))))}
        print(mode, [(r, b[0], len(b)) for r, b in events.items()])
        require(list(events) == (list(range(8, 20)) if mode == '600S' else []), 'different phases')
        for r in events:
            require(search(list(costs(pos, r, more=True))) is None, 'earlier start possible')
        if events:
            require(min(bits[0] for bits in events.values()) == 353, 'different earliest start')
            for r, expected in EXPECTED.items():
                result = compare(cc, rc, probe, r, events[min(19, max(8, r))])
                require(result == expected, 'different paired control')
                print(r, result)
    require(aligned(cc, probe) == 7, 'different aligned carry')


if __name__ == '__main__':
    check, reencode = d.b.load(Path(sys.argv[1]))
    audit(check, reencode, str(Path(sys.argv[2]).resolve()))
