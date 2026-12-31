# SPDX-License-Identifier: GPL-3.0-or-later
"""Cross an integer width boundary while holding the claim and symbol positions fixed."""
from collections import Counter
from pathlib import Path
import sys

import cancel1102d as d
from scope1102b import require

# Fixed 1102f reach-16 pattern. Origin is the penultimate data block.
SPLIT = (359, 361, 362, 363, 364, 368, 370, 372, 376, 377, 378, 379, 381, 382, 383, 385)
CASES = {'exact': (), 'split': SPLIT, 'first': (359,), 'next': (360,)}
LENGTHS = (19, 20, 21)
DELTAS = (-2, -1, 0, 1)


def counted(frames, lines, width):
    return tuple(f for f in frames if f < lines*width and f % width < width-2)


def support(frames, lines, width):
    kept = counted(frames, lines, width)
    by_line = Counter(f//width for f in kept)
    require(set(by_line) <= {lines-2, lines-1}, 'earlier extent')
    return by_line[lines-2], by_line[lines-1]


def check_support(name, offset, frames, lines):
    a, b = (support(frames, lines, w) for w in (34, 35))
    if name == 'split':
        for w in (34, 35):
            require(counted(frames, lines, w) == (offset+9, offset+27), 'different evidence')
        require((a, b) == ((0, 2), (1, 1)), 'different split')
    elif name == 'next':
        require((a, b) == ((0, 0), (0, 3)), 'different omission')
    elif name == 'first':
        require(max(a) >= 2 and max(b) >= 2, 'isolated bit credited')
    else:
        require(name == 'exact' and not frames, 'unexpected control')
    return a, b


def compare(cc, rc, probe, lines):
    require(cc.block_bytes('600S') == 45 and rc.TAIL == 2, 'unexpected geometry')
    size, bias = lines*45, 197
    case = ('600S', size, bias, True)
    offset = (lines-2)*360
    trials = [(name, bits, None) for name, bits in CASES.items()]
    result = {}
    for name, bits, _, pos in d.encode(probe, case, offset, trials):
        claim = bytearray((101*i+bias) % 256 for i in range(size))
        for bit in bits:
            q, r = divmod(offset+bit, 8)
            claim[q] ^= 1 << r
        frames = [p//40 for p in pos]
        pair = check_support(name, (lines-2)*36, frames, lines)
        rows = []
        for delta in DELTAS:
            budget = 35*lines+delta
            width = budget//lines
            real = max(pair[width-34]) < 2
            d.replay(cc, rc, case, lines, width, budget, claim, frames, real)
            if real and bits:
                d.replay(cc, rc, case, lines, width, budget, claim, frames, True, success=False)
            reject, count = d.b.physical_windows(rc, '600', budget, frames)
            require(reject == bool(bits), 'physical comparison changed')
            rows.append((real, count))
        print(size, name, pair, rows, flush=True)
        result[name] = rows
    return result


def verify(records):
    require(set(records) == set(LENGTHS), 'missing length')
    counts = Counter()
    for result in records.values():
        require(set(result) == set(CASES), 'missing control')
        for name, rows in result.items():
            for delta, (real, count) in zip(DELTAS, rows, strict=True):
                expect = name == 'exact' or (name == 'split' and delta >= 0) or (name == 'next' and delta < 0)
                require(real == expect and (count == 0 if name == 'exact' else count >= 2),
                        'unexpected credit')
                counts['exact' if name == 'exact' else ('credited' if real else 'rejected')] += 1
    return counts


if __name__ == '__main__':
    check, reencode = d.b.load(Path(sys.argv[1]))
    probe = str(Path(sys.argv[2]).resolve())
    print(verify({n: compare(check, reencode, probe, n) for n in LENGTHS}))
