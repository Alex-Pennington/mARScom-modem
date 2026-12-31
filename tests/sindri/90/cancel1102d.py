# SPDX-License-Identifier: GPL-3.0-or-later
"""Earliest hidden difference inside the last partly or fully checked 110A block."""
from collections import Counter
from functools import lru_cache
from pathlib import Path
import subprocess
import sys
from unittest.mock import patch

import parse1102b as parser
import scope1102b as b
from scope1102b import require

# mode, payload length, deterministic byte bias, partly examined
CASES = (('150S', 2178, 37, True), ('300S', 4356, 37, True), ('600S', 3960, 37, True),
         ('150S', 2189, 119, True), ('300S', 4378, 119, True), ('600S', 4005, 119, True),
         ('600S', 225, 119, False), ('600L', 1800, 119, False))


@lru_cache(None)
def mapping(probe, mode):
    """Return the output data symbol of each repeated coded bit, probes excluded."""
    src = list(map(int, subprocess.check_output([probe, mode], text=True).split()))
    n = 5760 if mode == '600L' else 720
    require(sorted(src) == list(range(n)), 'not a permutation')
    result = [None]*n
    for j, i in enumerate(src):
        result[i] = j
    return tuple(result)


def layout(cc, probe, case):
    mode, size, _, partial = case
    n = cc.block_bits(mode)
    lines = size//cc.block_bytes(mode)
    frame = 288 if mode.endswith('L') else 36
    block, reach = divmod(35*lines, frame) if partial else (lines-1, frame)
    require(2 < reach <= frame and (block+1)*n <= size*8, 'missing payload block')
    # The entire exposed part lies in the last printed line.
    require(not partial or reach <= 35, 'exposure spans lines')
    order = mapping(probe, mode)
    rep = len(order)//(2*n)
    require(2*n*rep == len(order), 'repetition')
    positions = [[tuple(order[2*(step*rep+r)+tap] for r in range(rep))
                  for tap in range(2)] for step in range(n)]
    cost = [tuple(sum(j//20 < reach-2 for j in row) for row in step) for step in positions]
    return block*n, lines, frame, block, reach, cost, positions


def arc(state, bit):
    reg = state | (bit << 6)
    return reg >> 1, (reg & 0x5b).bit_count() % 2, (reg & 0x79).bit_count() % 2


def minima(cost):
    """Minimum counted differences by exact first changed bit. Terminal state is free."""
    best = [(0, ())]*64
    out = [None]*len(cost)
    for i in reversed(range(len(cost))):
        a, b = cost[i]
        updated = []
        for state in range(64):
            options = []
            for bit in (0, 1):
                new, u, v = arc(state, bit)
                n, changes = best[new]
                options.append((n+a*u+b*v, (i,)+changes if bit else changes))
            if state == 0:
                out[i] = options[1]
            updated.append(min(options, key=lambda x: (x[0], len(x[1]), x[1])))
        best = updated
    return out


def moved(positions, changes):
    on = set(changes)
    require(len(on) == len(changes) and all(0 <= i < len(positions) for i in on), 'bad bits')
    state, result = 0, []
    for i, step in enumerate(positions):
        state, u, v = arc(state, int(i in on))
        for hit, pos in zip((u, v), step, strict=True):
            if hit:
                result.extend(pos)
    return sorted(result)


def fixtures(dp):
    """Use an unchanged payload, the earliest low-cost events and isolated onsets."""
    yield 'exact', (), 0
    seen = {()}
    for limit in (0, 1, 2):
        first = next(((n, bits) for n, bits in dp if n <= limit), None)
        if first is None:
            continue
        n, bits = first
        if bits in seen:
            continue
        yield f'at-most-{limit}', bits, n
        seen.add(bits)
        if len(bits) > 1 and bits[:1] not in seen:
            yield f'isolated-{limit}', bits[:1], None
            seen.add(bits[:1])
    if (len(dp)-2,) not in seen:
        yield 'previous', (len(dp)-2,), None


def encode(probe, case, offset, tests):
    mode, size, bias, _ = case
    marked = int(mode in ('150S', '300S'))
    requests = [' '.join(map(str, [mode, size, bias, marked, *(offset+i for i in bits)]))
                for _, bits, _ in tests]
    text = subprocess.check_output([probe], input='\n'.join(requests)+'\n', text=True)
    for (name, bits, predicted), line in zip(tests, text.splitlines(), strict=True):
        length, *pos = map(int, line.split())
        require(pos == sorted(set(pos)) and bool(bits) == bool(pos)
                and all(0 <= p < length and p % 40 < 20 for p in pos), 'invalid changes')
        yield name, bits, predicted, pos


def replay(cc, rc, case, lines, width, available, claim, frames, real, success=True):
    mode = case[0]
    tail = 'covered by the blocks' if mode in ('150S', '300S') else None
    with patch.object(parser, 'geometry', return_value=(lines, width, tail, available)):
        result = list(parser.replay(cc, rc, mode, claim, frames, 'drift', success=success))
    want = (cc.REAL, len(claim), True) if real else (cc.CONTENT_WRONG, 0, False)
    if success:
        require(result == [want, want], (mode, width, result, want))
    else:
        require(all(row[0] == cc.NO_DECODE for row in result), 'failure promoted')


def measure(cc, rc, probe, case):
    mode, size, bias, partial = case
    offset, lines, width, block, reach, cost, positions = layout(cc, probe, case)
    marked = mode in ('150S', '300S')
    budget = (cc.eom_blocks(mode, size)*36-1 if marked else lines*width-int(partial))
    printed = 35 if partial else width
    require(budget//lines == printed and rc.TAIL == 2, 'wrong span')
    dp = minima(cost)
    summary = tuple((sum(n <= k for n, _ in dp), next((i for i, (n, _) in enumerate(dp)
                                                       if n <= k), None)) for k in range(3))
    print(mode, size, summary, flush=True)
    results = []
    for name, bits, predicted, pos in encode(probe, case, offset, list(fixtures(dp))):
        claim = bytearray((101*i+bias) % 256 for i in range(size))
        for bit in bits:
            q, r = divmod(offset+bit, 8)
            claim[q] ^= 1 << r
        frames = [p//40 for p in pos]
        require(all(block <= f//width <= block+1 for f in frames), 'nonlocal support')
        actual = [(p//40 % width)*20+p % 40 for p in pos if p//40//width == block]
        require(actual == moved(positions, bits), 'encoder disagrees with trellis')
        used = sum(f < lines*printed and f % printed < printed-2 for f in frames)
        require(predicted is None or used == predicted, 'wrong support')
        real = used < (3 if mode == '600L' else 2)
        replay(cc, rc, case, lines, printed, budget, claim, frames, real)
        if bits and real:
            replay(cc, rc, case, lines, printed, budget, claim, frames, real, success=False)
        control = None
        if partial:
            reject, control = b.physical_windows(rc, mode[:-1], budget, frames)
            require(reject == bool(bits), 'same-budget control')
            if not marked:
                replay(cc, rc, case, lines, width, lines*width, claim, frames, not bits)
        row = name, (offset+bits[0] if bits else None), len(bits), used, real, control
        results.append(row)
        print(*row, flush=True)
    return summary, results


EXPECTED = {
    2178: ((0, None), (0, None), (2, 84)),
    2189: ((0, None), (0, None), (2, 84)),
    4356: ((1, 168), (22, 78), (73, 52)),
    4378: ((6, 80), (36, 78), (102, 2)),
    3960: ((14, 204), (167, 11), (234, 0)),
    4005: ((24, 186), (195, 6), (295, 0)),
    225: ((0, None), (0, None), (1, 359)),
    1800: ((0, None), (0, None), (1, 2879)),
}


def verify(records):
    require(set(records) == set(EXPECTED), 'incomplete lengths')
    counts = Counter()
    for n, (summary, rows) in records.items():
        require(summary == EXPECTED[n], 'different onset bound')
        for name, first, changes, used, real, control in rows:
            require((changes == 0) == (name == 'exact') == (first is None), 'identity')
            if not changes:
                require(real, 'control rejected')
                counts['exact'] += 1
            elif real:
                require((n in (4356, 4378, 3960, 4005) and name in ('at-most-0', 'at-most-1')
                         and changes > 1 and control > 1 and used < 2) or
                        (n == 1800 and first == 14399 and used == 2), 'unexpected pass')
                counts['wrong'] += 1
            else:
                counts['rejected'] += 1
    require(counts == {'exact': 8, 'wrong': 9, 'rejected': 29}, 'different coverage')
    return counts


if __name__ == '__main__':
    check, reencode = b.load(Path(sys.argv[1]))
    probe = str(Path(sys.argv[2]).resolve())
    print(verify({case[1]: measure(check, reencode, probe, case) for case in CASES}))
