# SPDX-License-Identifier: GPL-3.0-or-later
"""Exact symbol support and controlled checker reports. No RF, recording or receiver."""
from collections import defaultdict
from contextlib import redirect_stdout
from functools import lru_cache
from hashlib import sha256
from io import StringIO
from pathlib import Path
import subprocess
import sys

import numpy as np


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def load(root):
    for name, expected in [('tools/content_check.py', '5ceace4723a1b24cca8abb1c8384c50905f5cb23'),
                           ('third_party/m110-modem/test/rx/reencode_check.py',
                            '2b7111ec013005302ded92d830f758066645bb41')]:
        path = (root/name).resolve()
        require(subprocess.check_output(['git', 'hash-object', path], text=True).strip() == expected,
                'use 8f76186 checker sources')
        sys.path.insert(0, str(path.parent))
    import content_check as cc
    import reencode_check as rc
    require(Path(cc.__file__).resolve() == (root/'tools/content_check.py').resolve()
            and Path(rc.__file__).resolve() == path, 'wrong import')
    return cc, rc


@lru_cache(None)
def block(rc, rate, width, events, weak):
    # Apply the real decision functions to idealized far-miss counts.
    u, k = rc.FRAME[rate]
    miss = np.bincount(events, minlength=width)
    require(len(miss) == width and max(miss) <= u, 'bad frame count')
    pok = np.full(width, 15 if weak else k)
    dok = np.full(width, 15 if weak else u)-miss
    dp = np.zeros((width, len(rc.TAUS)), int)
    dd = dp.copy()
    if not weak:
        dd[:] = miss[:, None]
    sep = np.full(width, 1. if weak else 100.)
    buf = StringIO()
    with redirect_stdout(buf):
        rc.print_window_check(0, 0, width, pok, dok, dp, dd, u, k, sep, rate)
    line = buf.getvalue().splitlines()[-1]
    return line.split('; verdict ')[1], (pok.mean()/k, dok.mean()/u)


def geometry(cc, mode, size, kind):
    # For drift set the available frame budget explicitly. No timing claim.
    total = cc.eom_blocks(mode, size)
    physical = 288 if mode.endswith('L') else 36
    lines = size // cc.block_bytes(mode)
    if kind == 'drift':
        clipped = mode == '600S'
        available = (lines*physical-2) if clipped else (total*physical-1)
        require(clipped or lines >= total, 'needs actual tail processing')
        return lines, min(lines*physical, available)//lines, None if clipped else 'covered by the blocks', available
    require(lines == 2 and total == 3 and kind in ('marked', 'weak', 'absent'), 'unexpected tail')
    return (2, physical, None, 2*physical) if kind == 'absent' else (3, physical, 'checked', 3*physical)


def assess(cc, rc, mode, claim, frames, kind):
    n, width, tail, _ = geometry(cc, mode, len(claim), kind)
    events = defaultdict(list)
    for frame in frames:
        b, f = divmod(frame, width)
        events[b].append(f)
    words, rows = zip(*(block(rc, mode[:-1], width, tuple(events[b]), kind == 'weak' and b == 2)
                        for b in range(n)))
    require(all(cc.WINDOW_VERDICT_OK.fullmatch(w) for w in words), 'bad verdict')
    cut = 2 if tail == 'checked' else n
    m = dict(start_s=0., mode=mode, bytes=len(claim), sha=sha256(claim).hexdigest()[:12],
             garbled=False, success=True, blocks=list(rows[:cut]), tail=tail,
             tail_blocks=[(i+1, *rows[i]) for i in range(cut, n)], window=dict(enumerate(words, 1)))
    results = []
    for strict in (False, True):
        rec = dict(mode=mode, start_s=0., eom=int(bool(tail)))
        c = cc.content_check({'require-pass-reports': strict}, None, rec, bytes(claim), 0., 30.,
                             cache={(0., 30., 0.): (0, None, [m])})
        status = cc.burst_result(True, c)[0]
        require(cc.is_real(c) == (status == cc.REAL), 'inconsistent verdict')
        require(cc.burst_result(False, c)[0] == cc.NO_DECODE, 'failure promoted')
        results.append((status, c['verified_bytes']))
    require(results[0] == results[1], 'strict differs')
    seen = sum(f < n*width and f % width < width-rc.TAIL for f in frames)
    return (*results[0], seen)


def omitted(mode, size):
    # First whole byte starting in a block no line reaches. Next control
    # is at least one physical block earlier, rounded to whole bytes.
    bits = int(mode[:-1])*6//10
    lines = size//(bits//8)
    first_block = (35*lines+35)//36
    first_byte = (first_block*bits+7)//8
    return first_byte, first_byte-(bits+7)//8


def physical_windows(rc, rate, available, frames):
    """Repartition the same available frames. No credit or receiver decision."""
    events = defaultdict(list)
    for f in frames:
        if f < available:
            events[f//36].append(f % 36)
    rejected, counted = False, 0
    for i in range((available+35)//36):
        width = min(36, available-i*36)
        require(width > rc.TAIL, 'insufficient control')
        word, _ = block(rc, rate, width, tuple(events[i]), False)
        rejected |= word.startswith('NOT REAL')
        counted += sum(j < width-rc.TAIL for j in events[i])
    return rejected, counted


def measure(cc, rc, lines, parser=None):
    seen = set()
    for line in lines:
        mode, *values = line.split()
        size, byte, mask, count, *positions = map(int, values)
        key = mode, size, byte, mask
        require(key not in seen and 0 <= byte < size and 0 <= mask <= 255, 'bad input')
        seen.add(key)
        claim = bytearray((73*i+29) % 256 for i in range(size))
        claim[byte] ^= mask
        require(count == cc.eom_blocks(mode, size)*(288 if mode.endswith('L') else 36)*40,
                'incorrect EOM length')
        require(len(set(positions)) == len(positions) and bool(mask) == bool(positions)
                and all(0 <= p < count and p % 40 < 20 for p in positions), 'bad changes')
        if mask.bit_count() == 1:
            require(len(positions) == rc.CODE_WEIGHT*rc.REPEAT[mode[:-1]], 'single bit weight')
        frames = [p//40 for p in positions]
        for kind in (('marked', 'weak', 'absent') if size in (720, 90) else ('drift',)):
            status, verified, used = assess(cc, rc, mode, claim, frames, kind)
            if kind == 'drift':
                n, width, _, available = geometry(cc, mode, size, kind)
                require(width == 35 and n*width < available, 'not drifting')
                reject, counted = physical_windows(rc, mode[:-1], available, frames)
                require(reject == bool(mask) and bool(counted) == bool(mask), 'physical control differs')
                if byte >= omitted(mode, size)[0]:
                    require(all(f >= n*width for f in frames), 'changes inside printed lines')
            if parser and (kind == 'drift' or (byte == size-1 and mask in (0, 128))):
                parsed = list(parser(cc, rc, mode, claim, frames, kind))
                require(parsed == [(status, verified, status == cc.REAL)]*2, 'text parser mismatch')
                if size == 3960 and mask == 128 and byte == size-1:
                    failed = list(parser(cc, rc, mode, claim, frames, kind, success=False))
                    require(failed == [(cc.NO_DECODE, size, True), (cc.NO_DECODE, None, False)],
                            'failure accounting changed')
            yield (*key, kind, status, verified, used)


def expected():
    for mode, size in [('600L', 720), ('600S', 90)]:
        for kind in ('marked', 'weak', 'absent'):
            yield mode, size, size-1, 0, kind
            for byte in (size-1, size-2, size-size//4):
                for mask in range(1, 256):
                    yield mode, size, byte, mask, kind
    for mode, size in [('150S', 2178), ('300S', 4356), ('600S', 3960)]:
        yield mode, size, size-1, 0, 'drift'
        for byte in omitted(mode, size):
            yield mode, size, byte, 1, 'drift'
        for byte in (size-1, size//2):
            for i in range(8):
                yield mode, size, byte, 1 << i, 'drift'


def verify(cc, rows):
    todo = set(expected())
    passed = []
    for mode, size, byte, mask, kind, status, verified, used in rows:
        key = mode, size, byte, mask, kind
        require(key in todo, 'unknown or repeated comparison')
        todo.remove(key)
        last = byte == size-1
        terminal = mode == '600L' and last and mask == 128
        if kind == 'weak' and (not mask or terminal):
            want = cc.UNVERIFIED, size-1
        elif not mask or (terminal and kind == 'absent') or (kind == 'drift' and byte >= omitted(mode, size)[0]):
            want = cc.REAL, size
        else:
            want = cc.CONTENT_WRONG, 0
        require((status, verified) == want, 'different result')
        require(not mask or byte >= verified or status == cc.REAL, 'partial false credit')
        if mask and status == cc.REAL:
            require(used == (2 if kind == 'absent' else 0), 'unexpected symbol exposure')
            passed.append(key)
    require(not todo, 'incomplete evidence')
    return len(passed)


if __name__ == '__main__':
    from parse1102b import replay
    cc, rc = load(Path(sys.argv[1]))
    output = subprocess.check_output([sys.argv[2]], text=True)
    rows = list(measure(cc, rc, output.splitlines(), replay))
    print('Controlled comparisons', len(rows), 'wrong claims marked real', verify(cc, rows))
