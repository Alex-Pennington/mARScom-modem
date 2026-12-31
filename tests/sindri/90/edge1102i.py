# SPDX-License-Identifier: GPL-3.0-or-later
"""Matched first-frame probe and far-data checks at a partial physical block."""
from pathlib import Path
import sys

import numpy as np

import samples1102h as h
from scope1102b import require

LENGTHS = (8, 12)
REACHES = (10, 11)
BITS = (None, 0, 2)


LOCAL = (9, 13)


def isolate(rc, clean, start, undo):
    """Change only the specified probe segments immediately before the partial block."""
    require(undo in ((), (1,), (2,), (1, 2)), 'bad probe choice')
    alt = clean.copy()
    for segment in undo:
        frame = start-3+segment
        i = np.arange(40*frame+20, 40*frame+40)
        ref = rc.PSK8[rc.SCR[i % 160]]
        different = abs(clean[i]-ref) > 0.1
        alt[i[different]] *= -1
        require(different.sum() == 8 and np.allclose(alt[i], ref, atol=0.0002), 'different D pattern')
    return alt


def measure(rc, probe, lines, local=False):
    rng = np.random.default_rng(11020000+lines)
    payload = rng.bytes(45*lines)
    clean = h.encode(probe, payload)
    start = (lines-1)*36
    for setting in (((), (1,), (2,), (1, 2)) if local else (False, True)):
        plain = False if local else setting
        rx = h.sample(rc, isolate(rc, clean, start, setting) if local else clean, plain)
        for bit in BITS:
            claim = bytearray(payload)
            if bit is not None:
                claim[-45] ^= 1 << bit
            ref = h.encode(probe, claim) if bit is not None else clean
            changed = np.flatnonzero(abs(ref-clean) > 0.1)
            require(np.all(changed % 40 < 20), 'probe changed by payload')
            support = tuple(map(int, changed//40-start))
            tx = h.sample(rc, ref, plain) if bit is not None or local else rx
            for reach in REACHES:
                nf = start+reach
                obs = rc.frame_agreement(rx, 0, tx, 0, '600', nf, np.zeros(nf, dtype=int),
                                         soft=True, fpb=36)
                checks = h.windows(rc, obs, 36, lines)
                require(all(v == ('real', 0, 0) for v in checks[:-1]), 'prior window')
                _, data, _, deep, sep = obs
                ti = rc.TAUS.index(rc.TAU)
                end = nf-2
                hard = tuple(map(int, np.repeat(np.arange(reach-2), 20-data[start:end])))
                far = tuple(map(int, np.repeat(np.arange(reach-2), deep[start:end, ti])))
                yield (lines, setting, bit, reach), (support, hard, far, float(sep[start]), checks[-1])


def ideal(inverted):
    """Ideal BPSK gain, normalized wrong-point residual and separation."""
    require(0 < inverted < 20, 'invalid inversion count')
    gain = 1-inverted/20
    power = (1-gain)**2/np.log(2)
    return gain, (1+gain)**2/power, 4*gain**2/power


def contrast(rc, probe, lines):
    """Restore any one of the preceding D2 phase inversions to scrambler only."""
    start = (lines-1)*36
    nf = start+10
    pl = np.random.default_rng(11020000+lines).bytes(45*lines)
    clean = h.encode(probe, pl)
    undo = isolate(rc, clean, start, (2,))
    sites = np.flatnonzero(abs(undo-clean) > 0.1)
    require(len(sites) == 8, 'D2 locations')
    other = bytearray(pl)
    other[-45] ^= 1
    references = [h.sample(rc, x, False) for x in (clean, h.encode(probe, other))]
    for restored in range(-1, 8):
        rx = clean.copy()
        if restored >= 0:
            rx[sites[restored]] *= -1
        received = h.sample(rc, rx, False)
        for error, tx in enumerate(references):
            obs = rc.frame_agreement(received, 0, tx, 0, '600', nf, np.zeros(nf, dtype=int),
                                     soft=True, fpb=36)
            windows = h.windows(rc, obs, 36, lines)
            require(all(r == ('real', 0, 0) for r in windows[:-1]), 'unrelated window')
            yield (lines, restored, error), (float(obs[-1][start]), windows[-1])


HELD = (11, 14)
SUPPORT = {None: (), 0: (0, 1, 8, 16, 17, 18, 19, 26, 27, 35),
           2: (1, 7, 9, 16, 24, 25, 26, 27, 34, 34)}


def verify(rows, contrasts):
    """Require every pair and location, not just the aggregate verdict counts."""
    todo = {(n, s, b, r) for n in LENGTHS+LOCAL
            for s in ((False, True) if n in LENGTHS else ((), (1,), (2,), (1, 2)))
            for b in BITS for r in REACHES}
    checked = 0
    for key, (support, hard, far, sep, result) in rows:
        require(key in todo, 'unexpected or duplicate case')
        todo.remove(key)
        n, setting, bit, reach = key
        has_d2 = not setting if n in LENGTHS else 2 not in setting
        want = tuple(f for f in SUPPORT[bit] if f < reach-2)
        deep = tuple(f for f in want if f or not has_d2)
        require(tuple(support) == SUPPORT[bit] and tuple(hard) == want and tuple(far) == deep,
                'different symbol or error locations')
        require(abs(sep-ideal(8)[2]) < 0.1 if has_d2 else sep > 1000, 'unexpected separation')
        require(tuple(result) == ('real' if len(deep) < 2 else 'NOT REAL', 0, len(deep)),
                'wrong window decision')
        checked += 1
    require(not todo, 'missing pair')
    pending = {(n, j, err) for n in HELD for j in range(-1, 8) for err in (0, 1)}
    for key, (sep, result) in contrasts:
        require(key in pending, 'unexpected or duplicate contrast')
        pending.remove(key)
        _, j, err = key
        _, residual, predicted = ideal(8 if j == -1 else 7)
        require(abs(sep-predicted) < 0.1, 'wrong separation in contrast')
        misses = err*(1+int(residual > 15))
        require(tuple(result) == ('real' if misses < 2 else 'NOT REAL', 0, misses),
                'wrong contrast decision')
        checked += 1
    require(not pending, 'missing contrast')
    return checked


def audit(rc, probe):
    require(rc.TAU == 15 and rc.TAIL == 2 and rc.FRAME['600'] == (20, 20), 'wrong constants')
    rows = (x for n in LENGTHS+LOCAL for x in measure(rc, probe, n, n in LOCAL))
    contrasts = (x for n in HELD for x in contrast(rc, probe, n))
    return verify(rows, contrasts)


if __name__ == '__main__':
    _, checker = h.load(Path(sys.argv[1]))
    print(audit(checker, str(Path(sys.argv[2]).resolve())))
