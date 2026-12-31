# SPDX-License-Identifier: GPL-3.0-or-later
"""Measure line drift and carry using encoder support and controlled checker counts."""
from collections import Counter, defaultdict
from contextlib import redirect_stdout
from functools import lru_cache
from hashlib import sha256
from io import StringIO
from pathlib import Path
import subprocess
import sys

import numpy as np

import scope1102b as b
from scope1102b import require

DRIFT = {'150S': 2178, '300S': 4356, '600S': 3960}
EDGE = {'600L': 1080, '600S': 135}
SPOTS = (0x0101, 0x8001, 0x55aa, 0xffff, 0x81f0, 0xc540, 0x3980, 0x8a80, 0x0115, 0x0714)


def read(cc, rc, lines):
    groups = defaultdict(dict)
    for line in lines:
        mode, *fields = line.split()
        size, bit, mask, length, *pos = map(int, fields)
        width = 288 if mode.endswith('L') else 36
        require(length == cc.eom_blocks(mode, size)*width*40, 'wrong length')
        require(pos == sorted(set(pos)) and all(0 <= p < length and p % 40 < 20 for p in pos)
                and bool(mask) == bool(pos), 'invalid support')
        if mask == 1:
            require(len(pos) == rc.CODE_WEIGHT*rc.REPEAT[mode[:-1]], 'wrong basis weight')
        group = groups[mode, size]
        require((bit, mask) not in group, 'duplicate probe')
        group[bit, mask] = pos
    require(set(groups) == set(DRIFT.items()) | set(EDGE.items()), 'wrong mode or size')
    return groups


def width(lines, available):
    require(lines > 0 and available >= lines, 'bad budget')
    return min(36*lines, available)//lines


def support(pos, lines, w, skip=2):
    return sum(p//40 < w*lines and (p//40) % w < w-skip for p in pos)


def drift(cc, rc, mode, size, group):
    bits = cc.block_bits(mode)
    lines = size//cc.block_bytes(mode)
    start = 35*lines//36*bits
    stop = start+bits
    require(35*lines % 36 and stop < 8*size and rc.TAIL == 2, 'geometry changed')
    require(set(group) == {(i, 1) for i in range(start, stop+1)} | {(start, 0), (8*size-1, 1)},
            'missing boundary')
    require([width(lines, n) for n in (35*lines-1, 35*lines, 36*lines-1, 36*lines)]
            == [34, 35, 35, 36], 'wrong transition')
    for i in (stop, 8*size-1):
        require(min(group[i, 1])//40 >= 35*lines, 'influence before gap')
    counts = []
    for w in (35, 36):
        covered = [support(group[i, 1], lines, w) for i in range(start, stop)]
        # Separate total omission from loss solely in the two ignored frames.
        absent = sum(not support(group[i, 1], lines, w, 0) for i in range(start, stop))
        counts.append((min(covered), max(covered), covered.count(0), covered.count(1), absent))
    return lines, 35*lines % 36, 8*size-stop, counts


def combine(basis):
    """XOR support over binary symbols at fixed positions."""
    masks = [0]
    for x in basis:
        masks += [v ^ x for v in masks]
    return masks


def adjacent(mode, size, group):
    begin = 8*size-16
    require(set(group) == {(begin+i, 1) for i in range(16)} |
            {(begin, k) for k in (0, *SPOTS)}, 'incomplete basis')
    frame = 288 if mode.endswith('L') else 36
    offset = 2*frame*40

    def packed(pos):
        require(all(offset <= p < 2*offset for p in pos), 'outside data and carry')
        return sum(1 << (p-offset) for p in pos)

    basis = [packed(group[begin+i, 1]) for i in range(16)]
    lo, hi = combine(basis[:8]), combine(basis[8:])
    for k in SPOTS:
        require(lo[k % 256] ^ hi[k//256] == packed(group[begin, k]), 'nonlinear support')
    hit = (1 << (40*(frame-2)))-1
    tail = hit << (40*frame)
    hist = Counter()
    for i in range(1, 256):
        for j in range(1, 256):
            mask = lo[i] ^ hi[j]
            hist[(mask & hit).bit_count(), (mask & tail).bit_count()] += 1
    minimum = min(a for a, z in hist)
    arg = next(i+256*j for i in range(1, 256) for j in range(1, 256)
               if ((lo[i] ^ hi[j]) & hit).bit_count() == minimum)
    return hist, arg, lo, hi


@lru_cache(None)
def noisy(rc, w, count):
    """One far probe, remaining probes unchanged, strong separation."""
    pok = np.full(w, 20)
    dok = pok.copy()
    pok[0] -= 1
    dp = np.zeros((w, len(rc.TAUS)), int)
    dd = dp.copy()
    dp[0] = 1
    for i in range(count):
        dok[i % (w-2)] -= 1
        dd[i % (w-2)] += 1
    _, s = rc.window_check(pok, dok, dp[:, 0], dd[:, 0], 20, 20)
    require(s['far_probes'] == 1 and s['far_data'] == count, 'wrong counts')
    sep = np.full(w, 100.)
    require(not rc.one_byte_power(s, sep[:-2], '600')[0], 'guard unexpectedly passed')
    buf = StringIO()
    with redirect_stdout(buf):
        rc.print_window_check(0, 0, w, pok, dok, dp, dd, 20, 20, sep, '600')
    verdict = buf.getvalue().splitlines()[-1].split('; verdict ')[1]
    return verdict, (pok.mean()/20, dok.mean()/20)


def grade(cc, rc, mode, size, mask, coords, extra, kind):
    # Feed the checker representative reports. Counts alone determine the
    # window verdict at fixed separation and fixed probe agreement.
    w = 288 if mode.endswith('L') else 36
    claim = bytearray((53*i+7) % 256 for i in range(size))
    claim[-2] ^= mask % 256
    claim[-1] ^= mask//256
    blocks = [b.block(rc, '600', w, (), False)]*2
    a = tuple(p//40-2*w for p in coords if p//40 < 3*w)
    z = tuple(p//40-3*w for p in coords if p//40 >= 3*w)
    blocks.append(noisy(rc, w, sum(f < w-2 for f in a)) if extra else b.block(rc, '600', w, a, False))
    if kind != 'absent':
        blocks.append(b.block(rc, '600', w, z, kind == 'weak'))
    verdict, rows = zip(*blocks)
    require(all(cc.WINDOW_VERDICT_OK.fullmatch(v) for v in verdict), 'invalid report')
    m = dict(start_s=0., mode=mode, bytes=size, sha=sha256(claim).hexdigest()[:12],
             garbled=False, success=True, blocks=list(rows[:3]), tail='checked' if len(rows) == 4 else None,
             tail_blocks=[(4, *rows[3])] if len(rows) == 4 else [], window=dict(enumerate(verdict, 1)))
    results = []
    for strict in (False, True):
        rec = dict(mode=mode, start_s=0., eom=int(len(rows) == 4))
        c = cc.content_check({'require-pass-reports': strict}, None, rec, bytes(claim), 0., 30.,
                             cache={(0., 30., 0.): (0, None, [m])})
        require(cc.burst_result(False, c)[0] == cc.NO_DECODE, 'failure promoted')
        results.append((cc.burst_result(True, c)[0], c['verified_bytes']))
    require(results[0] == results[1], 'strictness mismatch')
    return results[0]


def boundary(cc, rc, mode, size, group):
    import parse1102b as parser
    from unittest.mock import patch
    lines = size//cc.block_bytes(mode)
    stop = (35*lines//36+1)*cc.block_bits(mode)
    # Include exact, two neighboring bits, first entirely missed bit and last bit.
    inputs = [(stop-cc.block_bits(mode), 0), (stop-2, 1), (stop-1, 1), (stop, 1), (8*size-1, 1)]
    marked = mode != '600S'
    budgets = [35*lines, cc.eom_blocks(mode, size)*36-1] if marked else [35*lines, 36*lines-1, 36*lines]
    for available in budgets:
        w = width(lines, available)
        layout = (lines, w, 'covered by the blocks' if marked else None, available)
        outcomes = []
        for bit, flag in inputs:
            claim = bytearray((53*i+7) % 256 for i in range(size))
            claim[bit//8] ^= flag << (bit%8)
            frames = [p//40 for p in group[bit, flag]]
            with patch.object(parser, 'geometry', return_value=layout):
                result = list(parser.replay(cc, rc, mode, claim, frames, 'drift'))
                if flag and bit == stop-1 and not marked and w == 35:
                    fail = list(parser.replay(cc, rc, mode, claim, frames, 'drift', success=False))
                    require(fail == [(cc.NO_DECODE, size, True), (cc.NO_DECODE, None, False)],
                            'failure interpretation')
            real = not flag or (w == 35 and (bit >= stop or (not marked and bit == stop-1)))
            want = (cc.REAL, size, True) if real else (cc.CONTENT_WRONG, 0, False)
            require(result == [want, want], (mode, bit, w, result))
            outcomes.append(int(real))
        yield available, ''.join(map(str, outcomes))


def terminal(cc, rc, mode, size, analysis):
    hist, arg, lo, hi = analysis
    w = 288 if mode.endswith('L') else 36
    hit = (1 << (40*(w-2)))-1
    require(sum(hist.values()) == 255**2 and min(a for a, z in hist) == 5
            and sum(c for (a, z), c in hist.items() if a == 5) == 3, 'adjacent minimum')
    require(sum(c for (a, z), c in hist.items() if a < 13) == 7007, 'probe split')
    require([((hi[j] & hit).bit_count()) for j in (128, 64)] == [2, 3], 'last-bit exposure')
    for extra in (0, 1):
        need = next(d for d in range(1, 40)
                    if rc.poisson_sf(d, 2*extra+20*(w-2)*np.exp(-rc.TAU)) < rc.ALPHA)
        require(need == (13 if extra else 3 if mode == '600L' else 2), 'different threshold')
        if extra:
            for d in {0, 2, 3} | {a for a, z in hist}:
                require(noisy(rc, w, d)[0].startswith('NOT VERIFIABLE' if d < need else 'NOT REAL'),
                        'wrong probe decision')
        require(arg == 0xc540, 'minimum moved')
        for mask in [0, 0x8000, 0x4000, *SPOTS]:
            code = lo[mask % 256] ^ hi[mask//256]
            coords = []
            while code:
                bit = code & -code
                coords.append(80*w+bit.bit_length()-1)
                code ^= bit
            for kind in ('absent', 'weak', 'strong'):
                a = sum(p//40 < 3*w-2 for p in coords)
                z = sum(3*w <= p//40 < 4*w-2 for p in coords)
                reject = 3 if mode == '600L' else 2
                if a >= need or (kind == 'strong' and z >= reject):
                    expected = cc.CONTENT_WRONG, 0
                elif extra:
                    expected = cc.UNVERIFIED, cc.covered_bytes(mode, 2)
                elif kind == 'weak':
                    expected = cc.UNVERIFIED, size-1
                else:
                    expected = cc.REAL, size
                result = grade(cc, rc, mode, size, mask, coords, extra, kind)
                require(result == expected, (mode, mask, extra, kind, result))
                yield extra, hex(mask), kind, result


def audit(cc, rc, groups):
    for mode, size in DRIFT.items():
        group = groups[mode, size]
        geometry = drift(cc, rc, mode, size, group)
        print(mode, size, geometry, list(boundary(cc, rc, mode, size, group)))
    for mode, size in EDGE.items():
        analysis = adjacent(mode, size, groups[mode, size])
        hist = analysis[0]
        for extra in (0, 1):
            need = 13 if extra else 3 if mode == '600L' else 2
            # When the data line abstains, a checked strong tail may still reject.
            tail_limit = 3 if mode == '600L' else 2
            under = sum(c for (a, z), c in hist.items() if a < need)
            both = sum(c for (a, z), c in hist.items() if a < need and z < tail_limit)
            print(mode, 'far probes', extra, 'below limit', under, 'also below tail', both)
        results = list(terminal(cc, rc, mode, size, analysis))
        print(mode, 'minimum', min(a for a, z in hist), 'reports', len(results),
              'altered real', [(p, k, t) for p, k, t, (r, _) in results if k != '0x0' and r == cc.REAL])


if __name__ == '__main__':
    check, reencode = b.load(Path(sys.argv[1]))
    data = subprocess.check_output([sys.argv[2]], text=True)
    audit(check, reencode, read(check, reencode, data.splitlines()))
