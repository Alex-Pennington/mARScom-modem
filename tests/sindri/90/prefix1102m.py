# SPDX-License-Identifier: GPL-3.0-or-later
"""Independent I07 specimen generator and paired stock playback diagnostic."""
from collections import Counter
from functools import lru_cache
import hashlib
import json
import re
from pathlib import Path
import sys
from time import process_time_ns
from unittest.mock import patch

import numpy as np
from scipy.signal import fftconvolve

from check1102l import compare, k, load, require
from controls1102l import symbols

MODE = '600L'
HELD = (6, 9, 12, 16, 20, 25)
LEVEL = (5, 7, 5, 7, None)
FIRST = 11023000
BITS = 2880
FRAMES = 288


def grid(index):
    require(index in range(len(LEVEL)), 'seed')
    positions = tuple(range(6, 26)) if index < 2 else HELD
    return [(d, side) for d in (0, *positions) for side in ('full', 'clip')]


@lru_cache(None)
def event(distance):
    """Minimum transmitted first-block Hamming weight, with no remerge."""
    require(1 <= distance <= 25, 'distance')
    states = {0: (0, 0, ())}
    for t in range(distance):
        nxt = {}
        for state, (weight, n, steps) in states.items():
            for bit in (0, 1):
                new, a, b = k.d.arc(state, bit)
                if new == 0:
                    continue
                record = (weight+a+b, n+bit, steps+(t,) if bit else steps)
                if new not in nxt or record < nxt[new]:
                    nxt[new] = record
        states = nxt
    w, _, steps = min(states.values())
    return w, tuple(BITS-distance+t for t in steps)


def claim_for(payload, distance):
    if distance == 0:
        return payload
    data = bytearray(payload)
    for bit in event(distance)[1]:
        data[bit//8] ^= 1 << (bit % 8)
    return bytes(data)


def support(clean, changed, distance):
    idx = np.flatnonzero(abs(clean-changed) > .1)
    frames = idx//40
    require(np.all(idx % 40 < 20) and np.all(frames < 2*FRAMES), 'unexpected symbols')
    start = int(sum(frames < FRAMES))
    require(start == (event(distance)[0] if distance else 0), 'encoder mismatch')
    require(bool(len(idx)-start) == bool(distance), 'difference did not span boundary')
    return [start, int(sum(frames < FRAMES-2)), len(idx)-start]


def observe(rc, cc, signal, claim, encode):
    readout = []
    original = rc.last_bits_check

    def inspect(mode, payload, blocks, keep):
        require(mode == MODE and payload == claim and blocks == 2, 'unexpected last-bit call')
        begin = process_time_ns()
        verdict, odds = original(mode, payload[:360], 1, keep)
        require(odds is not None and np.isfinite(odds), 'incomplete first-block observations')
        readout.append((verdict.split(':')[0], process_time_ns()-begin))
        return original(mode, payload, blocks, keep)

    start = process_time_ns()
    with patch.object(rc, 'last_bits_check', inspect):
        verdict, credit, real, _ = compare(cc, rc, MODE, signal, claim, encode, False)
    total = process_time_ns()-start
    require(len(readout) == 1, 'diagnostic missing')
    label, extra = readout[0]
    require(0 < extra < total and label in ('real', 'NOT REAL', 'NOT VERIFIABLE'), 'readout')
    return verdict, credit, real, label, extra, total


def measure(cc, rc, exe, index):
    seed, db = FIRST+index, LEVEL[index]
    data_rng, noise_rng = [np.random.default_rng(x) for x in np.random.SeedSequence(seed).spawn(2)]
    truth = data_rng.bytes(720)
    clean = symbols(exe, MODE, truth, False)
    received = k.j.h.sample(rc, clean, False)
    if db is not None:
        # Unit-energy receive filter. Complex noise energy per matched sample
        # is 2400/3000 times noise-to-signal power in the stated bandwidth.
        w = noise_rng.standard_normal(len(received)) + 1j*noise_rng.standard_normal(len(received))
        received += fftconvolve(w, rc.rrc(), mode='same') * np.sqrt(.4 * 10**(-db/10))
    signals = {'full': received, 'clip': received[:(FRAMES+1)*40*rc.SPS]}
    require(rc.frames_held(signals['clip'], 0, 40) == FRAMES, 'cutoff')
    require(rc.block_layout(MODE) == (BITS, FRAMES) and rc.TAIL == 2, 'layout')
    hashes = {s: hashlib.sha256(x.tobytes()).hexdigest() for s, x in signals.items()}

    @lru_cache(32)
    def encode(payload):
        return symbols(exe, MODE, payload)

    stop = 2*FRAMES*40
    require(np.array_equal(clean[:stop], encode(truth)[:stop]), 'reference changed payload')
    for dist, side in grid(index):
        claim = claim_for(truth, dist)
        counts = support(clean[:stop], encode(claim)[:stop], dist)
        verdict, credit, real, label, extra, total = observe(rc, cc, signals[side], claim, encode)
        yield dict(seed=seed, side=side, wave=hashes[side], distance=dist, support=counts,
                   verdict=verdict, credit=credit, real=real, prior=label, read_ns=extra,
                   total_ns=total, wrong_bytes=sum(a != b for a, b in zip(truth[:credit], claim[:credit])))


def audit(rows):
    keys = {(FIRST+i, d, side) for i in range(5) for d, side in grid(i)}
    groups, wave, counts = {}, {}, {}
    for r in rows:
        seed, d, side = key = r['seed'], r['distance'], r['side']
        require(key in keys, 'unexpected or repeated row')
        keys.remove(key)
        require(re.fullmatch('[0-9a-f]{64}', r['wave']), 'wave digest')
        w, visible, carry = r['support']
        require(all(type(v) is int for v in r['support']) and
                w == (event(d)[0] if d else 0) and 0 <= visible <= w and
                (1 <= carry <= 12 if d else carry == 0), 'coded support')
        require(r['prior'] in ('real', 'NOT REAL', 'NOT VERIFIABLE'), 'readout')
        require(r['verdict'] in ('content ok', 'content wrong', 'content not verifiable'),
                'parser label')
        require(wave.setdefault((seed,side), r['wave']) == r['wave'], 'unpaired wave')
        require(counts.setdefault(d, r['support']) == r['support'], 'support changed')
        credit, real = r['credit'], r['real']
        require(type(credit) is int and 0 <= credit <= 720 and type(real) is bool, 'credit')
        require(real == (r['verdict'] == 'content ok') == (credit == 720), 'verdict')
        require(r['verdict'] != 'content wrong' or not credit, 'wrong verdict with credit')
        require(all(type(r[k]) is int for k in ('read_ns', 'total_ns', 'wrong_bytes')), 'counters')
        require(0 < r['read_ns'] < r['total_ns'], 'cost')
        changed = set(i//8 for i in event(d)[1]) if d else set()
        require(sum(i < credit for i in changed) == r['wrong_bytes'], 'wrong-byte count')
        g = groups.setdefault((seed,side), Counter())
        g['claims'] += 1
        g['abstain'] += r['verdict'] == 'content not verifiable'
        g['err_credit'] += bool(r['wrong_bytes'])
        g['err_bytes'] += r['wrong_bytes']
        g['err_real'] += d != 0 and real
        g['hidden'] += bool(r['wrong_bytes']) and r['prior'] == 'real'
        if not real and credit and r['prior'] != 'real':
            g['flag_wrong'] += bool(r['wrong_bytes'])
            g['flag_clean_prefix'] += not r['wrong_bytes']
        g['full_exact_loss'] += not d and side == 'full' and not real
        g['true_credit'] += credit if not d else 0
        g['true_flag'] += not d and r['prior'] != 'real'
    require(not keys and len(set(wave.values())) == 10, 'missing or reused input')
    return groups


if __name__ == '__main__':
    if sys.argv[1] == 'score':
        rows = [json.loads(s) for f in sys.argv[2:] for s in Path(f).read_text().splitlines()]
        for group, result in sorted(audit(rows).items()):
            print(group, dict(result))
    else:
        cc, rc = load(Path(sys.argv[1]))
        for i in map(int, sys.argv[3:]):
            for row in measure(cc, rc, str(Path(sys.argv[2]).resolve()), i):
                print(json.dumps(row, sort_keys=True), flush=True)
