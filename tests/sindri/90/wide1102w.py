# SPDX-License-Identifier: GPL-3.0-or-later
"""1102w. Blind search for short two-bit alternatives, 1200S playback only."""
from collections import Counter
from functools import lru_cache
import hashlib
import json
import math
from pathlib import Path
import resource
import sys
from time import process_time_ns

import numpy as np

import tail1102v as v
from tail1102v import q, s, t, u, require

GROUPS = (range(11037000, 11037004), range(11037010, 11037014))
PAIRS = tuple((i, i+gap) for i in range(714) for gap in range(1, 7) if i+gap < 714)
LIMIT = math.log(4*len(PAIRS)/1e-6)


def table():
    # Masks are XORed in each dibit before restricting to visible data.
    indices, offsets, histogram = [], [], Counter()
    for bits in PAIRS:
        offsets.append(len(indices))
        cells = [(j, m) for j, m in s.combined(bits) if j < 680]
        histogram[sum(m.bit_count() for j, m in cells)] += 1
        indices.extend(680*(m-1)+j for j, m in cells)
    require(len(PAIRS) == 4263 and min(histogram) == 7 and histogram[7] == 16
            and histogram[8] == 137 and set(s.PAIRS).issubset(PAIRS), 'coverage')
    return np.asarray(indices), np.asarray(offsets)


INDEX, OFFSET = table()


def scores(delta):
    require(delta.shape == (4, 3, 680) and np.isfinite(delta).all(), 'data costs')
    return np.add.reduceat(delta.reshape(4, -1)[:, INDEX], OFFSET, axis=1)


def peak(rc, obs):
    r, sym = obs['r'][:144], obs['tsym'][:144]
    require(r.shape == sym.shape == (144, 40), 'frames')
    scr, labels = q.labels(rc, sym)
    rows = np.arange(144).reshape(4, 36)[:, :34]
    probe = r[rows, 20:] * np.conj(rc.PSK8[scr[rows, 20:]])
    prev = probe[:, np.maximum(np.arange(34)-1, 0)]
    z = np.concatenate((prev, probe), axis=2)
    gain = z.mean(axis=2, keepdims=True)
    power = np.median(abs(z-gain)**2, axis=2, keepdims=True)/np.log(2)+1e-30
    scale = np.maximum(power, np.median(power, axis=1, keepdims=True))
    data = r[rows, :20]
    cost = abs(data-gain*rc.PSK8[sym[rows, :20]])**2
    gray = np.asarray(rc.GRAY['1200'])
    changes = []
    for mask in (1, 2, 3):
        alt = (gray[labels[rows] ^ mask] + scr[rows, :20]) % 8
        delta = (cost-abs(data-gain*rc.PSK8[alt])**2)/scale
        require(np.isfinite(delta).all(), 'nonfinite score')
        changes.append(np.clip(delta, -10., 10.).reshape(4, 680))
    values = scores(np.stack(changes, axis=1))
    b, i = map(int, np.unravel_index(values.argmax(), values.shape))
    return float(values[b, i]), b, PAIRS[i]


def veto(base, best):
    if not base[2]:
        require(best is None, 'unexpected search')
        return base
    require(base == s.BASE and best is not None and math.isfinite(best[0])
            and best[1] in range(4) and tuple(best[2]) in PAIRS, 'invalid alternative')
    return s.ABSTAIN if best[0] >= LIMIT else base


ROSTER = {'flat': t.CASES,
          'after0': (s.TRUE, v.ERRORS[0], (0, (24, 25)), (0, (105, 106))),
          'after1': (s.TRUE, v.ERRORS[1], (1, (127, 130)), (1, (154, 155))),
          'dip': (s.TRUE,), 'clean': (s.TRUE,)}


def inputs(rc, exe, seed):
    truth, (dip, flat) = u.twins(rc, exe, seed)
    clean = q.k.j.h.sample(rc, q.symbols(exe, q.MODE, truth, False), False)
    clean.flags.writeable = False
    inputs = dict(flat=flat, after0=v.taper(clean, flat, 40*rc.SPS, 0),
                  after1=v.taper(clean, flat, 40*rc.SPS, 1), dip=dip, clean=clean)
    return truth, inputs


def measure(cc, rc, exe, truth, wave, cases):
    @lru_cache(24)
    def encode(data):
        return q.symbols(exe, q.MODE, data)
    for block, bits in cases:
        data = bytearray(truth)
        for bit in bits:
            data[90*block+bit//8] ^= 1 << (bit % 8)
        claim = bytes(data)
        s.confirm(rc, encode(truth), encode(claim), block, bits)
        x, _, obs = s.arm(cc, rc, rc.frame_agreement, wave, claim, encode)
        start = process_time_ns()
        x['pair'] = s.pair_peak(rc, obs)
        x['whole'] = q.apply(x['screened'], x['pair'])
        if x['screened'][2]:
            x['cpu'] += process_time_ns()-start
        start = process_time_ns()
        best = peak(rc, obs) if x['whole'][2] else None
        trial = veto(x['whole'], best)
        extra = process_time_ns()-start
        yield dict(block=block, bits=bits, baseline=x, best=best, trial=trial, extra=extra)


def audit(rows, mode):
    cases = ROSTER[mode]
    ref = v.audit(rows, cases)
    c = Counter(base_ns=ref['ns'])
    for r, (block, bits) in zip(rows, cases, strict=True):
        base, trial = tuple(r['baseline']['whole']), tuple(r['trial'])
        require(trial == veto(base, r['best']) and type(r['extra']) is int
                and r['extra'] >= 0, 'unmatched trial')
        c['extra_ns'] += r['extra']
        if bits:
            c['wrong_trials'] += 1
            c['base_wrong'] += base[2]
            c['trial_wrong'] += trial[2]
            c['stopped'] += base[2] and not trial[2]
            c['new_wrong'] += trial[2] and not base[2]
            c['false_prefix'] += not trial[2] and trial[1] > block*90+bits[0]//8
        else:
            c['true_trials'] += 1
            c['base_true'] += base[2]
            c['trial_true'] += trial[2]
            c['gain'] += trial[2] and not base[2]
            c['loss'] += base[2] and not trial[2]
            c['prefix'] += not base[2] and base[1] > 0
            c['lost_bytes'] += max(0, base[1]-trial[1])
            c['clean_fail'] += mode == 'clean' and trial != s.BASE
    return c


def safe(c):
    return not any(c[k] for k in ('new_wrong', 'loss', 'lost_bytes', 'clean_fail'))


def main(root, exe, out, group, verify=False):
    require(group in (0, 1) and not out.is_relative_to(Path(__file__).resolve().parents[3]),
            'output or group')
    cc, rc = q.load(root)
    q.verify_layout(rc)
    seen = set()
    for g in range(group+1):
        total = Counter()
        for seed in GROUPS[g]:
            truth, waves = inputs(rc, exe, seed)
            for mode in list(ROSTER)[::(-1 if seed % 2 else 1)]:
                wave = waves[mode]
                sha = hashlib.sha256(wave.tobytes()).hexdigest()
                require(sha not in seen, 'wave reuse')
                seen.add(sha)
                path = out/f'{seed}-{mode}.json'
                if not verify and g == group and not path.exists():
                    tmp = path.with_suffix('.part')
                    with tmp.open('x') as f:
                        rows = list(measure(cc, rc, exe, truth, wave, ROSTER[mode]))
                        audit(rows, mode)
                        json.dump([seed, mode, sha, rows], f, allow_nan=False)
                    tmp.rename(path)
                n, label, h, rows = json.loads(path.read_text())
                require((n, label, h) == (seed, mode, sha), 'stale')
                counts = audit(rows, mode)
                total.update(counts)
                require(safe(counts), 'unsafe change')
                if counts['base_wrong'] or counts['false_prefix']:
                    print(seed, mode, dict(+counts), flush=True)
        print(g, dict(total), resource.getrusage(resource.RUSAGE_SELF).ru_maxrss, flush=True)


if __name__ == '__main__':
    main(Path(sys.argv[1]), str(Path(sys.argv[2]).resolve()), Path(sys.argv[3]).resolve(),
         int(sys.argv[4]), sys.argv[5:] == ['--verify'])
