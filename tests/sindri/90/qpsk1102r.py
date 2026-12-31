# SPDX-License-Identifier: GPL-3.0-or-later
"""I28 QPSK cycle 1. Offline paired 1200S challenge, fixed-timing playback."""
from collections import Counter
from functools import lru_cache
import hashlib
import json
import subprocess
from pathlib import Path
import resource
import sys
from time import process_time_ns
from unittest.mock import patch

import numpy as np
from scipy.signal import fftconvolve

from check1102l import compare, k, load, require
import scalar1102r as gate

MODE = '1200S'
BASE = (11030000, 11030010)
DB = (8, 8, 8, 8, 9, 9, None)
BITS = (364, 413, 3, 0)
CASES = ((-1, -1),) + tuple((b, i) for b in range(4) for i in BITS)
OK, OPEN, WRONG = 'content ok', 'content not verifiable', 'content wrong'


def symbols(exe, mode, payload, end=True):
    request = ' '.join(map(str, [mode, len(payload), int(end), *payload])).encode()
    raw = subprocess.check_output([exe], input=request)
    z = np.frombuffer(raw, dtype=np.complex64).astype(complex)
    require(len(payload) == 360 and z.size == 5*1440 and
            np.allclose(abs(z), 1., atol=.0002, rtol=0.), 'symbol layout')
    return z


def verify_layout(rc):
    require(rc.block_layout(MODE) == (720, 36) and rc.TAIL == 2 and
            rc.CODE_WEIGHT == 10 and rc.REPEAT['1200'] == 1 and
            tuple(rc.GRAY['1200']) == (0, 2, 6, 4), 'baseline')
    inverse = np.argsort(rc.fetch_order(MODE))
    for bit in range(714):
        changed = [2*(bit+t)+j for t in range(7) for j, g in enumerate(rc.POLY)
                   if g & (64 >> t)]
        expect = tuple(sorted((int(i//2), 2 >> int(i % 2)) for i in inverse[changed]))
        require(gate.ALL[bit] == expect, 'map mismatch')
    require([i for i, v in gate.EVENTS.items() if len(v) == 7] == list(BITS[:2])
            and min(i for i, v in gate.EVENTS.items() if len(v) == 8) == BITS[2]
            and BITS[3] not in gate.EVENTS, 'controls')


def labels(rc, phase):
    scr = rc.SCR[np.arange(144*40) % 160].reshape(144, 40)
    raw = (phase[:, :20] - scr[:, :20]) % 8
    require(np.all(raw % 2 == 0), 'off constellation')
    return scr, np.array([0, 1, 3, 2])[raw//2]


def check_change(rc, ref, changed, block, bit):
    observed = tuple(np.flatnonzero(abs(changed-ref) > .1))
    if block < 0:
        require(not observed, 'true claim')
        return
    positions = [block*1440+j//20*40+j % 20 for j, _ in gate.ALL[bit]]
    require(observed == tuple(positions), 'transmitter map')
    phase = np.rint(np.angle(ref[:5760])/(np.pi/4)).astype(int).reshape(144, 40) % 8
    _, dibits = labels(rc, phase)
    for idx, (j, mask) in zip(positions, gate.ALL[bit], strict=True):
        t = dibits[36*block+j//20, j % 20]
        rotation = gate.GRAY[t ^ mask] * gate.GRAY[t].conjugate()
        require(abs(changed[idx]-ref[idx]*rotation) < .0002, 'transmitter rotation')


def strongest(rc, obs):
    r, phase = obs['r'][:144], obs['tsym'][:144]
    require(r.shape == phase.shape == (144, 40), 'incomplete frames')
    scr, dibits = labels(rc, phase)
    ref = np.column_stack((phase[:, :20], scr[:, 20:]))
    rows = r * np.conj(rc.PSK8[ref])
    return gate.strongest(rows.tolist(), dibits.tolist())


def apply(result, peak):
    if not result[2]:
        return result
    require(result == (OK, 360, True) and peak and np.isfinite(peak[0]), 'scope')
    return (OPEN, 0, False) if peak[0] >= gate.LIMIT else result


def arm(cc, rc, signal, claim, encode, trial):
    keep = []
    original = rc.frame_agreement

    def observe(*args, **kw):
        out = original(*args, **kw)
        if kw.get('keep') is not None:
            keep.append(kw['keep'])
        return out

    started = process_time_ns()
    with patch.object(rc, 'frame_agreement', observe):
        result = compare(cc, rc, MODE, signal, claim, encode, False)[:3]
    require(len(keep) == 1, 'expected one soft read')
    peak = strongest(rc, keep[0]) if trial and result[2] else None
    output = apply(result, peak) if trial else result
    return result, output, peak, process_time_ns()-started


def measure(cc, rc, exe, seed):
    group = next(b for b in BASE if seed in range(b, b+7))
    j = seed-group
    db = DB[j]
    a, b = [np.random.default_rng(y) for y in np.random.SeedSequence(seed).spawn(2)]
    truth = a.bytes(360)
    clean = symbols(exe, MODE, truth, False)
    signal = k.j.h.sample(rc, clean, False)
    if db is not None:
        z = b.standard_normal(len(signal)) + 1j*b.standard_normal(len(signal))
        signal += fftconvolve(z, rc.rrc(), mode='same') * np.sqrt(.4*10**(-db/10))
    signal.flags.writeable = False
    wave = hashlib.sha256(signal.tobytes()).hexdigest()

    @lru_cache(48)
    def encode(data):
        return symbols(exe, MODE, data)

    ref = encode(truth)
    require(np.array_equal(ref[:5760], clean[:5760]), 'reference')
    for n, (block, i) in enumerate(CASES):
        data = bytearray(truth)
        if block >= 0:
            data[90*block+i//8] ^= 1 << (i % 8)
        claim = bytes(data)
        check_change(rc, ref, encode(claim), block, i)
        order = '10' if (n+j) % 2 else '01'
        arms = {tag: arm(cc, rc, signal, claim, encode, tag == '1') for tag in order}
        require(arms['0'][0] == arms['1'][0], 'stock mismatch')
        yield dict(seed=seed, block=block, bit=i, wave=wave, order=order,
                   stock=arms['0'][1], trial=arms['1'][1], peak=arms['1'][2],
                   cpu=[arms[t][3] for t in '01'],
                   rss=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)


def collect(root, exe, out, index):
    cc, rc = load(root)
    verify_layout(rc)
    require(index in (0, 1), 'group')
    for seed in range(BASE[index], BASE[index]+7):
        path = out/f'{seed}.jsonl'
        if path.exists():
            require(audit([json.loads(x) for x in path.read_text().splitlines()], [seed]), 'existing')
            continue
        tmp = path.with_suffix('.part')
        with tmp.open('x') as f:
            for row in measure(cc, rc, exe, seed):
                print(json.dumps(row, allow_nan=False), file=f, flush=True)
        audit([json.loads(x) for x in tmp.read_text().splitlines()], [seed])
        tmp.rename(path)
        print(seed, flush=True)


def audit(rows, seeds):
    stats, waves = {}, {}
    keys = [(s, n, b, i) for s in seeds for n, (b, i) in enumerate(CASES)]
    for row, (seed, n, b, i) in zip(rows, keys, strict=True):
        j = seed % 10
        require([row[t] for t in ('seed', 'block', 'bit')] == [seed, b, i], 'roster')
        require(row['order'] == ('10' if (n+j) % 2 else '01'), 'order')
        wave = row['wave']
        require(len(bytes.fromhex(wave)) == 32 and waves.setdefault(seed, wave) == wave, 'wave')
        a, z = tuple(row['stock']), tuple(row['trial'])
        for v, credit, real in (a, z):
            require(type(real) is bool and type(credit) is int and 0 <= credit <= 360 and
                    real == (v == OK) == (credit == 360) and v in (OK, OPEN, WRONG) and
                    (v != WRONG or not credit), 'decision')
        peak = row['peak']
        require((peak is not None) == a[2], 'observation')
        if peak is not None:
            require(len(peak) == 3 and -90 <= peak[0] <= 90 and peak[1] in range(4) and
                    peak[2] in gate.EVENTS, 'peak')
        require(z == apply(a, peak), 'transition')
        require(len(row['cpu']) == 2 and all(type(v) is int and v > 0
                                             for v in [*row['cpu'], row['rss']]), 'cost')
        c = stats.setdefault(seed, Counter())
        label = 'true' if b < 0 else 'ten' if i == 0 else 'eight' if i == 3 else 'seven'
        c[label] += 1
        c['cpu0'] += row['cpu'][0]
        c['cpu1'] += row['cpu'][1]
        c['peak_kib'] = max(c['peak_kib'], row['rss'])
        for k, result in enumerate((a, z)):
            c[label+str(k)] += result[2]
            c['abstain'+str(k)] += result[0] == OPEN
            c['bad_partial'+str(k)] += b >= 0 and not result[2] and result[1] > 90*b+i//8
        c['new_wrong'] += b >= 0 and z[2] and not a[2]
        c['loss'] += b < 0 and a[2] and not z[2]
        c['gain'] += b < 0 and not a[2] and z[2]
        c['stopped'] += b >= 0 and a[2] and not z[2]
        c['located'] += b >= 0 and a[2] and not z[2] and tuple(peak[1:]) == (b, i)
    require(len(set(waves.values())) == len(seeds), 'reused signal')
    return stats


def summary(out, groups):
    seeds = [b+j for b in BASE[:groups] for j in range(7)]
    stats = audit([json.loads(line) for s in seeds for line in
                   (out/f'{s}.jsonl').read_text().splitlines()], seeds)
    for s, c in stats.items():
        print(s, dict(+c))
    require(groups in (1, 2), "group count")
    clean = all(stats[b+6]['true1'] == 1 for b in BASE[:groups])
    whole = sum(stats.values(), Counter())
    safe = clean and not any(whole[key] for key in ('new_wrong', 'bad_partial1', 'loss'))
    passed = (groups == 2 and safe and not any(whole[t+'1'] for t in ('seven', 'eight', 'ten'))
              and any(stats[BASE[1]+i]['stopped'] for i in range(7)))
    print('safe', safe, 'preliminary pass', passed)
    return safe, passed


if __name__ == '__main__':
    if sys.argv[1] == 'score':
        summary(Path(sys.argv[2]), int(sys.argv[3]))
    else:
        out = Path(sys.argv[3]).resolve()
        require(not out.is_relative_to(Path(__file__).resolve().parents[3]), 'private output required')
        index = int(sys.argv[4])
        if index == 1:
            require(summary(out, 1)[0], 'stop after safety failure')
        collect(Path(sys.argv[1]), str(Path(sys.argv[2]).resolve()), out, index)
        summary(out, index+1)
