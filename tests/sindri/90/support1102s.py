# SPDX-License-Identifier: GPL-3.0-or-later
"""I28 / R34. Fixed-timing 1200S support diagnostics. No receiver changes."""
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
from scipy.stats import binom, ncx2

from edge1102o import local
import qpsk1102r as q
from qpsk1102r import gate, require

START = (11032000, 11032010)
DB = (8, 8, 8, 8, 9, None)
TRUE = (-1, ())
SINGLE = (3, (413,))
FRESH = (TRUE, (0, (384,)), (1, (384,)), SINGLE, (3, (0,)),
         (3, (27, 28)), (1, (29, 32)), (3, (413, 416)))
OLD = {11030000: (TRUE,), 11030013: (TRUE,), 11030012: (TRUE, SINGLE)}
BASE = (q.OK, 360, True)
ABSTAIN = (q.OPEN, 0, False)


def combined(bits):
    delta = {}
    for bit in bits:
        for j, mask in gate.ALL[bit]:
            delta[j] = delta.get(j, 0) ^ mask
    return tuple(sorted((j, mask) for j, mask in delta.items() if mask))


def minimum_pairs():
    events = {}
    for i in range(714):
        for j in range(i+1, min(i+7, 714)):
            visible = tuple((k, v) for k, v in combined((i, j)) if k < 680)
            weight = sum(v.bit_count() for k, v in visible)
            require(weight >= 7, 'unseen support')
            if weight == 7:
                events[i, j] = visible
    require(len(events) == 16 and all(bits in events for b, bits in FRESH if len(bits) == 2),
            'unexpected minimum family')
    return events


PAIRS = minimum_pairs()


def confirm(rc, ref, altered, b, bits):
    if len(bits) <= 1:
        return q.check_change(rc, ref, altered, b, bits[0] if bits else -1)
    phase = np.rint(np.angle(ref[:5760])/(np.pi/4)).astype(int).reshape(144, 40) % 8
    _, label = q.labels(rc, phase)
    predicted = ref.copy()
    for j, mask in combined(bits):
        f, col = 36*b+j//20, j % 20
        t = label[f, col]
        predicted[40*f+col] *= gate.GRAY[t ^ mask]*gate.GRAY[t].conjugate()
    require(np.allclose(predicted, altered, rtol=0, atol=.0002), 'two-bit map')


def pair_peak(rc, obs):
    """Largest score on 64 alternatives. Never uses the true claim or the injected positions."""
    r, phase = obs['r'][:144], obs['tsym'][:144]
    scr, dibits = q.labels(rc, phase)
    gray = np.array(rc.GRAY['1200'])
    peaks = []
    for b in range(4):
        sl = slice(36*b, 36*b+34)
        probes = r[sl, 20:]*np.conj(rc.PSK8[scr[sl, 20:]])
        z = np.column_stack((np.vstack((probes[:1], probes[:-1])), probes))
        g = z.mean(1)[:, None]
        var = np.median(abs(z-g)**2, axis=1)/np.log(2) + 1e-30
        scale = np.maximum(var, np.median(var))[:, None]
        data = r[sl, :20]
        was = abs(data - g*rc.PSK8[phase[sl, :20]])**2
        gains = {}
        for m in (1, 2, 3):
            target = (gray[dibits[sl] ^ m] + scr[sl, :20]) % 8
            delta = (was - abs(data-g*rc.PSK8[target])**2)/scale
            require(np.isfinite(delta).all(), 'invalid likelihood')
            gains[m] = np.clip(delta, -10., 10.).ravel()
        peaks.append(max((sum(float(gains[m][j]) for j, m in cells), b, bits)
                         for bits, cells in PAIRS.items()))
    return max(peaks)


def windows(rc, soft):
    pok, dok, deep_p, deep_d, sep = soft
    index = rc.TAUS.index(rc.TAU)
    out = []
    for b in range(4):
        sl = slice(36*b, 36*b+34)
        _, s = rc.window_check(pok[sl], dok[sl], deep_p[sl, index], deep_d[sl, index],
                               20, 20, tail=0)
        fit = rc.fits(s['probe_ok']/680, s['data_ok']/680, 680, 680)
        verified = rc.one_byte_power(s, sep[sl], '1200')[0]
        needed = next((i for i in range(1, 11) if rc.poisson_sf(i, s['expected']) < rc.ALPHA), 11)
        chance = ncx2.sf(2*rc.TAU, 2, 2*sep[sl])
        power = float(binom.sf(needed-1, 10, chance.mean()))
        out.append(dict(first=float(sep[sl][0]), far_p=s['far_probes'], far_d=s['far_data'],
                        need=needed, power=power, fit=bool(fit), consistent=s['verdict']=='real',
                        supported=bool(verified)))
    return out


def reset_decision(prior, proposed):
    # Only a previously unsupported claim may acquire a whole approval.
    if prior[0] == q.WRONG or not prior[2] and not proposed[2]:
        return prior
    return proposed


def arm(cc, rc, fn, signal, claim, encode):
    reads = []

    def capture(*args, **kw):
        res = fn(*args, **kw)
        if kw.get('keep') is not None:
            reads.append((res, kw['keep']))
        return res

    start = process_time_ns()
    with patch.object(rc, 'frame_agreement', capture):
        verdict = q.compare(cc, rc, q.MODE, signal, claim, encode, False)
    require(len(reads) == 1, 'soft reads')
    soft, obs = reads[0]
    stock = verdict[:3]
    peak = q.strongest(rc, obs) if stock[2] else None
    decision = q.apply(stock, peak)
    cpu = process_time_ns()-start
    if peak is None:
        peak = q.strongest(rc, obs)  # diagnostic only, not charged to admission
    return dict(raw=stock, last=verdict[3], single=peak, screened=decision,
                windows=windows(rc, soft), cpu=cpu), soft, obs


def measure(cc, rc, exe, seed):
    db = 8 if seed in OLD else DB[seed % 10]
    a, b = [np.random.default_rng(x) for x in np.random.SeedSequence(seed).spawn(2)]
    truth = a.bytes(360)
    signal = q.k.j.h.sample(rc, q.symbols(exe, q.MODE, truth, False), False)
    if db is not None:
        z = b.standard_normal(len(signal)) + 1j*b.standard_normal(len(signal))
        signal += fftconvolve(z, rc.rrc(), mode='same') * np.sqrt(.4*10**(-db/10))
    signal.flags.writeable = False
    digest = hashlib.sha256(signal.tobytes()).hexdigest()

    @lru_cache(24)
    def encode(payload):
        return q.symbols(exe, q.MODE, payload)

    functions = (rc.frame_agreement, local(rc))
    for n, (block, bits) in enumerate(OLD.get(seed, FRESH)):
        data = bytearray(truth)
        for i in bits:
            data[90*block+i//8] ^= 1 << (i % 8)
        claim = bytes(data)
        confirm(rc, encode(truth), encode(claim), block, bits)
        order = (1, 0) if (n+seed) % 2 else (0, 1)
        runs = {k: arm(cc, rc, functions[k], signal, claim, encode) for k in order}
        x, s0, obs = runs[0]
        y, s1, other = runs[1]
        require(x['last'] == y['last'] and x['single'] == y['single'] and
                all(np.array_equal(obs[k], other[k]) for k in ('r', 'tsym')), 'observations')
        for k, (a0, a1) in enumerate(zip(s0, s1, strict=True)):
            # Only later starts can move. Ignore padding after the fourth block.
            ii = np.arange(144)
            if k >= 2:
                ii = np.delete(ii, [36, 72, 108])
            require(np.array_equal(a0[ii], a1[ii]), 'off-edge change')
        prior = x['screened']
        trial = reset_decision(prior, y['screened'])
        start = process_time_ns()
        peak = pair_peak(rc, obs) if prior[2] else None
        shadow = q.apply(prior, peak)
        extra = process_time_ns()-start
        if peak is None:
            peak = pair_peak(rc, obs)
        yield dict(seed=seed, wave=digest, block=block, bits=bits, order=order, stock=x,
                   reset=y, trial=trial, shadow=shadow, pair=peak, extra=extra,
                   rss=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)


def audit(rows, seed):
    expected = OLD.get(seed, FRESH)
    require(len(rows) == len(expected) and len(set(r['wave'] for r in rows)) == 1, 'coverage')
    c = Counter()
    for n, (r, (b, bits)) in enumerate(zip(rows, expected, strict=True)):
        require((r['seed'], r['block'], tuple(r['bits'])) == (seed, b, bits)
                and len(bytes.fromhex(r['wave'])) == 32 and
                tuple(r['order']) == ((1, 0) if (n+seed) % 2 else (0, 1)), 'roster')
        x, y = r['stock'], r['reset']
        for a in (x, y):
            require(a['cpu'] > 0 and len(a['windows']) == 4 and
                    math.isfinite(a['single'][0]) and a['single'][2] in gate.EVENTS and
                    tuple(a['screened']) == q.apply(tuple(a['raw']), a['single']), 'screen')
        require(math.isfinite(r['pair'][0]) and tuple(r['pair'][2]) in PAIRS and
                r['extra'] > 0 and r['rss'] > 0, 'pair')
        prior = tuple(x['screened'])
        require(tuple(r['trial']) == reset_decision(prior, tuple(y['screened']))
                and tuple(r['shadow']) == q.apply(prior, r['pair']), 'transition')
        if seed in OLD:
            target = {11030000: (q.OPEN, 89, False), 11030013: (q.OPEN, 269, False),
                      11030012: BASE}[seed]
            require(tuple(x['raw']) == target and prior == (ABSTAIN if bits else target),
                    'retained control')
        c['pairs'] += 1
        c['cpu0'] += x['cpu']
        c['cpu1'] += y['cpu']
        c['extra'] += r['extra']
        c['peak_kib'] = max(c['peak_kib'], r['rss'])
        for k, a in [('base', prior), ('reset', r['trial']), ('pair', r['shadow'])]:
            v, credit, real = a
            require(type(credit) is int and 0 <= credit <= 360 and type(real) is bool and
                    (v == q.OK) == real == (credit == 360) and v in (q.OK, q.OPEN, q.WRONG)
                    and (v != q.WRONG or credit == 0), 'verdict')
            label = ('true', 'one', 'two')[len(bits)]
            c[k+'_'+label] += real
            c[k+'_bad'] += bool(bits and not real and credit > b*90+bits[0]//8)
            c[k+'_loss'] += not bits and prior[2] and not real
            c[k+'_gain'] += not bits and real and not prior[2]
            c[k+'_new'] += bool(bits and real and not prior[2])
            c[k+'_stop'] += bool(bits and prior[2] and not real)
            c[k+'_open'] += v == q.OPEN
    return c


def summarize(root, seeds):
    waves, out = set(), Counter()
    for seed in seeds:
        path = root/f'{seed}.jsonl'
        rows = [json.loads(line) for line in path.read_text().splitlines()]
        c = audit(rows, seed)
        require(rows[0]['wave'] not in waves, 'wave reuse')
        waves.add(rows[0]['wave'])
        print(seed, dict(+c))
        peak = max(out['peak_kib'], c['peak_kib'])
        out.update(c)
        out['peak_kib'] = peak
    print('total', dict(+out))
    return out


def safe(c):
    return not any(c[k+'_'+v] for k in ('reset', 'pair') for v in ('loss', 'bad', 'new'))


def main(root, exe, out, group):
    groups = [list(OLD)] + [list(range(s, s+6)) for s in START]
    require(group in range(3) and not out.is_relative_to(Path(__file__).resolve().parents[3]),
            'invalid group or private location')
    cc, rc = q.load(root)
    q.verify_layout(rc)
    previous = [s for g in groups[:group] for s in g]
    require(safe(summarize(out, previous)), 'earlier safety failure')
    for seed in groups[group]:
        path = out/f'{seed}.jsonl'
        if path.exists():
            require(safe(summarize(out, [seed])), 'existing safety failure')
            continue
        tmp = path.with_suffix('.part')
        with tmp.open('x') as f:
            for r in measure(cc, rc, exe, seed):
                print(json.dumps(r, allow_nan=False), file=f, flush=True)
        counts = audit([json.loads(x) for x in tmp.read_text().splitlines()], seed)
        tmp.rename(path)
        print(seed, dict(+counts), flush=True)
        require(safe(counts), 'safety failure')
    summarize(out, groups[group])


if __name__ == '__main__':
    main(Path(sys.argv[1]), str(Path(sys.argv[2]).resolve()), Path(sys.argv[3]).resolve(),
         int(sys.argv[4]))
