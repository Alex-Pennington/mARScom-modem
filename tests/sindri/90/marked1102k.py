# SPDX-License-Identifier: GPL-3.0-or-later
"""Can removing only frame-zero evidence change a marked short-mode decision?"""
from pathlib import Path
import sys
import subprocess

import numpy as np

import printed1102j as j

import phase1102e as p
from scope1102b import require

d = p.d
MODES = ('150S', '300S')


def costs(positions, reach):
    """Each output may have several copies, including multiple copies in frame zero."""
    return [tuple((sum(j//20 == 0 for j in row), sum(0 < j//20 < reach-2 for j in row))
                  for row in step) for step in positions]


def shortest(positions, reach):
    """Shortest by bit count then lexicographic. Start at zero, end unconstrained."""
    states = {(0, 0, 0): ()}
    for i, pair in enumerate(costs(positions, reach)):
        nxt = {}
        for (state, total, visible), bits in states.items():
            for bit in (0, 1):
                reg, a, b = d.arc(state, bit)
                zero = a*pair[0][0]+b*pair[1][0]
                other = a*pair[0][1]+b*pair[1][1]
                if visible+other > 1:
                    continue
                key = reg, min(2, total+zero+other), visible+other
                seq = bits+(i,) if bit else bits
                if key not in nxt or (len(seq), seq) < (len(nxt[key]), nxt[key]):
                    nxt[key] = seq
        states = nxt
    result = [bits for (_, total, _), bits in states.items() if total == 2]
    return min(result, key=lambda bits: (len(bits), bits), default=None)


def boundary(positions, reach):
    """Reject every nonzero error at the old boundary even without frame zero."""
    reduced = [tuple(b for a, b in step) for step in costs(positions, reach)]
    return min(n for n, bits in d.minima(reduced))


def find(cc, probe, mode):
    stop = p.BREAKS[mode][1]
    *_, pos = d.layout(cc, probe, p.fixture(cc, mode, stop))
    require(boundary(pos, stop) == 2, 'old threshold moved')
    for reach in range(stop-1, 2, -1):
        bits = shortest(pos, reach)
        if bits:
            frames = tuple(j//20 for j in d.moved(pos, bits) if j//20 < reach-2)
            require(len(frames) >= 2 and sum(f > 0 for f in frames) <= 1, 'invalid contrast')
            return reach, bits, frames
    raise ValueError('no contrast')


CASES = {
    '150S': (12, (69, 71, 73, 77, 78, 79, 82, 88, 89), (0, 0, 1)),
    '300S': (20, (178, 179), (0, 1)),
}


def symbols(cc, exe, mode, payload):
    request = ' '.join(map(str, [mode, len(payload), *payload])).encode()
    z = np.frombuffer(subprocess.check_output([exe], input=request), dtype=np.complex64).astype(complex)
    require(z.size == cc.eom_blocks(mode, len(payload))*1440 and
            np.allclose(abs(z), 1, atol=0.0002, rtol=0), 'wrong marked symbols')
    return z


def inputs(cc, exe, mode, multiple):
    reach, bits, frames = CASES[mode]
    lines = 36*multiple-reach
    size = cc.block_bytes(mode)*lines
    total = cc.eom_blocks(mode, size)
    n = total*36-1
    block, span = divmod(35*lines, 36)
    width = cc.block_bits(mode)
    first = block*36
    require(n//lines == 35 and total <= lines and span == reach and (block+1)*width <= size*8,
            'unexpected marker position')
    payload = np.random.default_rng(11022000+lines).bytes(size)
    wrong = bytearray(payload)
    for bit in bits:
        byte, offset = divmod(block*width+bit, 8)
        wrong[byte] ^= 1 << offset

    def encode(buf):
        return symbols(cc, exe, mode, buf)

    clean = encode(payload)
    moved = np.flatnonzero(abs(clean-encode(wrong)) > 0.1)
    require(np.all(moved % 40 < 20) and moved.min()//40 >= first, 'probe or earlier change')
    counted = tuple(v//40-first for v in moved if v//40 < first+reach-2)
    require(counted == frames, 'encoder support changed')
    return lines, n, first, clean, payload, bytes(wrong), encode


def trial(cc, rc, exe, mode, multiple):
    lines, n, first, clean, payload, wrong, encode = inputs(cc, exe, mode, multiple)
    for restored in (False, True):
        received = j.h.sample(rc, j.e.isolate(rc, clean, first, (2,) if restored else ()), False)
        for err, claim in enumerate((payload, wrong)):
            hard = CASES[mode][2] if err else ()
            expected = hard, tuple(i for i in hard if i or restored)
            credit = j.playback(cc, rc, received, claim, lines, expected, mode, 1, n, first, encode)
            yield (mode, multiple, restored, err), credit


def verify(records):
    todo = {(m, x, r, b) for m in MODES for x in (5, 6) for r in (False, True) for b in (0, 1)}
    totals = [0, 0, 0]
    for key, credit in records:
        require(key in todo, 'missing key or duplicate')
        todo.remove(key)
        _, _, restored, err = key
        require(credit == (not err or not restored), 'different paired decision')
        totals[(1+int(restored)) if err else 0] += int(credit)
    require(not todo, 'incomplete')
    return totals


if __name__ == '__main__':
    check, checker = j.h.load(Path(sys.argv[1]))
    mapping, encoder = (str(Path(arg).resolve()) for arg in sys.argv[2:])
    for label in MODES:
        require(find(check, mapping, label) == CASES[label], 'unexpected nearest witness')
    print(verify(row for label in MODES for mult in (5, 6)
                 for row in trial(check, checker, encoder, label, mult)))
