# SPDX-License-Identifier: GPL-3.0-or-later
"""I28 cycle 2. A veto on four fully approved, unmarked 600S blocks."""
from collections import Counter
from functools import lru_cache
import hashlib
import json
import math
from pathlib import Path
import resource
import sys
from time import process_time_ns
from unittest.mock import patch

import numpy as np
from scipy.signal import fftconvolve

from visible1102n import MODE, compare, k, load, positions, require, symbols

BASE = (11026000, 11026010)
DB = (5, 5, 5, 5, 6, 6, None)
BITS = (258, 335, 336, 24, 7)
CASES = ((-1, -1),) + tuple((b, i) for b in range(4) for i in BITS)
LIMIT = math.log(504 / 1e-6)
OK, OPEN, WRONG = 'content ok', 'content not verifiable', 'content wrong'


@lru_cache(None)
def alternatives(rc):
    # Excludes the six bits which do not remerge and all fully visible events.
    visible = {i: tuple(j for j in pos if j < 34*40) for i, pos in positions(rc).items()}
    probes = [(i, pos) for i, pos in visible.items() if len(pos) < 10]
    require(Counter(len(v) for i, v in probes) == {6: 3, 7: 9, 8: 45, 9: 69}, 'support')
    require([i for i, v in probes if len(v) == 6] == list(BITS[:3]), 'minimizers')
    require(len(visible[24]) == 8 and len(visible[7]) == 10, 'controls')
    return tuple(probes)


def strongest(rc, obs):
    """Best log fit advantage over the claimed BPSK sequence. No case metadata."""
    r, labels = obs['r'], obs['tsym']
    require(r.shape == labels.shape and r.shape[0] >= 144 and r.shape[1] == 40, 'short input')
    scr = rc.SCR[np.arange(34*40) % 160].reshape(34, 40)
    choices = alternatives(rc)
    best = []
    for b in range(4):
        sl = slice(36*b, 36*b+34)
        y, t = r[sl], labels[sl]
        require(np.all(np.isfinite(y)) and np.all((t[:, :20]-scr[:, :20]) % 4 == 0), 'symbols')
        z = y[:, 20:] * np.conj(rc.PSK8[scr[:, 20:]])
        both = np.hstack((np.vstack((z[:1], z[:-1])), z))
        gain = both.mean(1)[:, None]
        noise = np.median(abs(both-gain)**2, axis=1) / math.log(2) + 1e-30
        scale = np.maximum(noise, np.median(noise))[:, None]
        prediction = gain * rc.PSK8[t]
        delta = (abs(y-prediction)**2 - abs(y+prediction)**2) / scale
        require(np.all(np.isfinite(delta)), 'invalid residual')
        clipped = np.clip(delta, -10., 10.).ravel()
        best.append(max((sum(float(clipped[j]) for j in indices), b, i) for i, indices in choices))
    return max(best)


def apply(result, peak):
    if not result[2]:
        return result
    require(result == (OK, 180, True) and peak and math.isfinite(peak[0]), 'scope')
    return (OPEN, 0, False) if peak[0] >= LIMIT else result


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
    truth = a.bytes(180)
    clean = symbols(exe, MODE, truth, False)
    signal = k.j.h.sample(rc, clean, False)
    if db is not None:
        z = b.standard_normal(len(signal)) + 1j*b.standard_normal(len(signal))
        signal += fftconvolve(z, rc.rrc(), mode='same') * np.sqrt(.4*10**(-db/10))
    signal.flags.writeable = False
    wave = hashlib.sha256(signal.tobytes()).hexdigest()
    mapping = positions(rc)

    @lru_cache(48)
    def encode(data):
        return symbols(exe, MODE, data)

    ref = encode(truth)
    require(np.array_equal(ref[:5760], clean[:5760]), 'reference')
    for n, (block, i) in enumerate(CASES):
        data = bytearray(truth)
        if block >= 0:
            data[45*block+i//8] ^= 1 << (i % 8)
        claim = bytes(data)
        diff = tuple(np.flatnonzero(abs(encode(claim)-ref) > .1))
        expected = () if block < 0 else tuple(y+block*1440 for y in mapping[i])
        require(diff == expected, 'C++ map mismatch')
        order = '10' if (n+j) % 2 else '01'
        arms = {tag: arm(cc, rc, signal, claim, encode, tag == '1') for tag in order}
        require(arms['0'][0] == arms['1'][0], 'stock mismatch')
        yield dict(seed=seed, block=block, bit=i, wave=wave, order=order,
                   stock=arms['0'][1], trial=arms['1'][1], peak=arms['1'][2],
                   cpu=[arms[t][3] for t in '01'],
                   rss=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)


def collect(root, exe, out, index):
    cc, rc = load(root)
    alternatives(rc)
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
            require(type(real) is bool and type(credit) is int and 0 <= credit <= 180 and
                    real == (v == OK) == (credit == 180) and v in (OK, OPEN, WRONG) and
                    (v != WRONG or not credit), 'decision')
        peak = row['peak']
        require((peak is not None) == a[2], 'observation')
        if peak is not None:
            require(len(peak) == 3 and -90 <= peak[0] <= 90 and peak[1] in range(4) and
                    peak[2] in range(354), 'peak')
        require(z == apply(a, peak), 'transition')
        require(len(row['cpu']) == 2 and all(type(v) is int and v > 0
                                             for v in [*row['cpu'], row['rss']]), 'cost')
        c = stats.setdefault(seed, Counter())
        label = 'true' if b < 0 else 'ten' if i == 7 else 'eight' if i == 24 else 'six'
        c[label] += 1
        c['cpu0'] += row['cpu'][0]
        c['cpu1'] += row['cpu'][1]
        c['peak_kib'] = max(c['peak_kib'], row['rss'])
        for k, result in enumerate((a, z)):
            c[label+str(k)] += result[2]
            c['abstain'+str(k)] += result[0] == OPEN
            c['bad_partial'+str(k)] += b >= 0 and not result[2] and result[1] > 45*b+i//8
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
    clean = all(stats[b+6]['true1'] == 1 for b in BASE[:groups])
    whole = sum(stats.values(), Counter())
    safe = clean and not any(whole[key] for key in ('new_wrong', 'bad_partial1', 'loss'))
    passed = (groups == 2 and safe and not any(whole[t+'1'] for t in ('six', 'eight', 'ten'))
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
