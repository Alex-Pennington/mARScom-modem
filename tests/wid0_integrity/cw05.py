# SPDX-License-Identifier: GPL-3.0-or-later
"""Paired, stock-first CW05 acquisition fallback. Test executable only."""
from collections import Counter, namedtuple
from pathlib import Path
from tempfile import TemporaryDirectory
import json
import math
import subprocess
import sys

import cw02
import cw04
from cw01_stock import HERE, ROOT, check

FILES = cw02.SOURCES + ('cw02.py', 'cw05.py', 'cw05.inc')
OLD = {(26125601, 'early'): '8c233cdec9e38fa5c50c4d48ae1f9e78515dae12346227ef2d05aa6ae20d97f4',
       (26125601, 'full'): '99ef571b2cea41f0b5176fa1617234d6ca859eaaddaf917b3ba83e35914e02e3',
       (26125603, 'early'): '08166a392895adf9df2f03497fde1f91aefd2516a2f411b0652286a5395eb873'}
Row = namedtuple('Row', 'shift mask acq lock ok wid il k raw attempt eom end blocks votes parity data shape got')


def build(out):
    def transform(source):
        base, _ = source.split('    const auto prefix = audio.size();')
        return base+(HERE/'cw05.inc').read_text()
    cw02.build(out, transform=transform, sources=FILES)


def roster(group):
    check(group in (0, 1, 2), 'group')
    if not group:
        yield from OLD
        return
    first = 26125700+4*(group-1)
    for seed in range(first, first+4):
        modes = ('dual', 'early', 'full') + (('clean',) if seed == first else ())
        modes += ('other', 'othercw') if seed % 2 else ('null', 'nullcw')
        for mode in modes[::-1] if seed % 2 else modes:
            yield seed, mode


def parse(line):
    values = line.split()
    check(len(values) == 18, 'fields')
    x = Row(*map(int, values[:15]), float(values[15]), values[16],
            b'' if values[17] == '-' else bytes.fromhex(values[17]))
    check(all(a in (0, 1) for a in (x.acq, x.ok, x.attempt, x.eom, x.parity))
          and 0 <= x.mask < 8 and x.blocks >= 0 and x.votes >= 0 and math.isfinite(x.data)
          and (x.end >= 0 if x.eom else x.end == -1)
          and (x.acq or not (x.ok or x.attempt or x.mask))
          and (x.attempt or not (x.blocks or x.eom or x.got)), 'invalid receiver')
    return x


def target(x):
    return (x.ok, x.wid, x.il, x.k) == (1, 0, 1, 7)


def eligible(x):
    return x.acq and not (x.ok or x.attempt or x.eom or x.got or x.blocks) and x.wid <= 0


def select(base, retries, length):
    expected = []
    if eligible(base):
        for shift in (-2, -1, 1, 2):
            t = base.lock + shift*2304
            if t+63 >= 0 and t-63 < length:
                expected.append(shift)
    check([x.shift for x in retries] == expected and not (base.shift or base.mask), 'windows')
    supported = []
    conflict = False
    for i, x in enumerate(retries):
        check(not x.acq or abs(x.lock-base.lock-x.shift*2304) <= 64, 'refinement outside window')
        check(not x.mask or (target(x) and x.shape == 'nine-fixed'), 'frame mask')
        confirmed = x.mask.bit_count() >= 2
        check(confirmed or not x.attempt, 'unguarded payload')
        conflict |= x.ok and not target(x)
        if confirmed:
            supported.append(i)
            conflict |= not (x.attempt and x.eom and x.got and x.end == 8*len(x.got))
            y = retries[supported[0]]
            conflict |= x.got != y.got or x.raw != y.raw or abs(x.data-y.data) > 24
    return -1 if conflict or not supported else supported[0]


def classify(x, truth):
    if not x.eom:
        return 'M'
    if target(x) and x.attempt and x.got == truth and x.end == 8*len(truth):
        return 'E'
    return 'W'


def audit(seed, mode, size, lines, prior=None):
    payload, *nums = lines[0].split()
    truth = bytes.fromhex(payload)
    cpu, extra, rss, peak, chosen = map(int, nums)
    check(len(truth) == 15-seed%2 and 32 <= min(truth) and max(truth) <= 126
          and min(cpu, rss) > 0 and extra >= 0 and peak >= rss and size % 8 == 0, 'metadata')
    base, *alt = map(parse, lines[1:])
    check(chosen == select(base, alt, size//8), 'decision mismatch')
    trial = base if chosen < 0 else alt[chosen]
    if (seed, mode) in OLD:
        check(prior and payload == prior[0], 'retained payload')
        _, flags, _, _, _ = cw04.arm(prior[1], '0', truth, False)
        check(flags == (base.acq, base.ok, base.wid, base.il, base.attempt, base.eom,
                        base.end, base.blocks, base.got) and eligible(base)
              and tuple(map(int, prior[2].split()[:3])) == (base.k, base.votes, base.parity),
              'native control')
    guarded = mode in ('null', 'nullcw', 'other', 'othercw')
    if guarded:
        check(chosen < 0 and not any(x.attempt or x.mask.bit_count() >= 2 for x in alt),
              'control escalation')
        if mode.startswith('null'):
            check(not (base.ok or base.attempt or base.eom or any(x.ok for x in alt)), 'noise')
        else:
            check(not base.ok or base.wid == 1, 'other selected wrong WID')
    pair = classify(base, truth)+classify(trial, truth) if not guarded else 'control'
    check(mode != 'clean' or pair == 'EE', 'clean damage')
    c = Counter(base_ns=cpu, extra_ns=extra, rss=peak, base_rss=rss, records=1,
                retries=len(alt), active=int(bool(alt)), locks=sum(x.acq for x in alt),
                valid=sum(x.ok for x in alt), two=sum(x.mask.bit_count() >= 2 for x in alt),
                accepted=int(chosen >= 0), noise_lock=int(mode.startswith('null') and base.acq),
                wid1=int(mode.startswith('other') and base.ok and base.wid == 1))
    c[mode+'_'+pair] += 1
    return c, pair, base, alt


def collect(out, old, group):
    pin = cw02.pin(out, FILES)
    check(pin == (out/'pin').read_text(), 'source or binary changed')
    seen = set()
    total = Counter()
    for g in range(group+1):
        for seed, mode in roster(g):
            prior = None
            name = f'{seed}-{mode}'
            if not g:
                wave = old/(name+'.f64')
                _, n, m, sha, prior = json.loads((old/(name+'.json')).read_text())
                check((n, m, sha) == (seed, mode, OLD[seed, mode]) and cw02.digest(wave) == sha,
                      'retained inputs')
            record = out/(name+'.json')
            if g == group and not record.exists():
                tmp = record.with_suffix('.part')
                with TemporaryDirectory(dir=out) as tmpdir, tmp.open('x') as f:
                    if g:
                        wave = Path(tmpdir)/'signal'
                    lines = subprocess.check_output([out/'pair', str(seed), mode, '01', wave],
                                                    text=True, timeout=20).splitlines()
                    json.dump([pin, seed, mode, cw02.digest(wave), wave.stat().st_size, lines], f)
                tmp.rename(record)
            key, n, m, digest, size, lines = json.loads(record.read_text())
            check((key, n, m) == (pin, seed, mode) and len(bytes.fromhex(digest)) == 32
                  and digest not in seen and (g or digest == OLD[seed, mode]) and size > 8832*8,
                  'duplicate or stale')
            seen.add(digest)
            c, pair, base, alt = audit(seed, mode, size, lines, prior)
            if g == group:
                for key in ('rss', 'base_rss'):
                    total[key] = max(total[key], c.pop(key))
                total.update(c)
                print(seed, mode, pair, base.lock, base.shape, base.wid, base.ok,
                      [(x.shift, x.lock, x.ok, x.mask, x.votes, x.eom) for x in alt], flush=True)
            check(pair not in ('MW', 'EW', 'EM'), 'adverse change')
    print(dict(total))


if __name__ == '__main__':
    out = Path(sys.argv[1]).resolve()
    check(not out.is_relative_to(ROOT), 'external output only')
    if sys.argv[2] == 'build':
        check(not out.exists(), 'use a fresh build directory')
        build(out)
    else:
        collect(out, Path(sys.argv[3]).resolve(), int(sys.argv[2]))
