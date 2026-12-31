# SPDX-License-Identifier: GPL-3.0-or-later
"""CW04. Stock receiver only. Matched early/late sweep exposure."""
from array import array
from collections import Counter
import hashlib
import json
import math
from pathlib import Path
import subprocess
import sys

from cw01_stock import HERE, ROOT, PINS, arm, check
from cw02 import replace

FIRST = 26125600
MODES = ('dual', 'full', 'early', 'late')
CUT = 8832
FILES = ('cw04_stock.inc', 'cw04.py', 'cw02.py', 'cw01_stock.cpp', 'cw01_stock.py')


def build(out):
    def git(*args):
        return subprocess.check_output(['git', '-C', ROOT, *args], text=True).strip()
    pins = dict(PINS)
    pins['tests/wid0_integrity/cw01_stock.cpp'] = '7edec6b2a1ac080e763de391fb31fe2a71e459fd'
    for path, sha in pins.items():
        check(git('rev-parse', 'HEAD:'+path) == sha and not git('status', '--porcelain', '--', path),
              'source '+path)
    tree = ROOT/'third_party/m110-modem'
    (out/'channel').mkdir()
    channel = (tree/'src/channel/appe_channel.h').read_text()
    (out/'channel/appe_channel.h').write_text(replace(channel,
        'return cd(normal(), normal()) * std::sqrt(0.5);',
        'double im = normal(); double re = normal(); return cd(re, im) * std::sqrt(0.5);'))
    tx = (tree/'test/110d/wid0_ber_fixture.cpp').read_text().split('int main(')[0]
    tx = replace(tx, '#include "io/wav_file.h"', '').replace('m110a::sample_t', 'double')
    tx = replace(tx, 'kLongInterleaver = 3;', 'kLongInterleaver = 1;')
    tx = replace(tx, 'kPreambleFrames = 20;', 'kPreambleFrames = 3;')
    base, _ = (HERE/'cw01_stock.cpp').read_text().split('    const auto prefix = audio.size();')
    (out/'main.cpp').write_text(tx+'\n'+base+(HERE/'cw04_stock.inc').read_text())
    subprocess.run(['g++', '-O2', '-ffp-contract=off', '-std=c++17', '-static', '-pthread',
                    '-I'+str(out), '-I'+str(tree/'src'), '-I'+str(HERE), out/'main.cpp',
                    '-o', out/'stock'], check=True, timeout=60)


def identity():
    d = hashlib.sha256()
    for f in FILES:
        d.update(hashlib.sha256((HERE/f).read_bytes()).digest())
    return d.hexdigest()


def roster(seed):
    check(type(seed) is int and FIRST <= seed < FIRST+8, 'bad seed')
    return (('clean',) if seed % 4 == 0 else ()) + (MODES[::-1] if seed % 2 else MODES)


def check_audio(waves):
    ordinary, full, early, late = (waves[m] for m in MODES)
    check(len(ordinary) > CUT+48 and len({len(w) for w in waves.values()}) == 1, 'length')
    check(ordinary[:CUT-48] == late[:CUT-48] and ordinary[CUT+48:] == early[CUT+48:],
          'leak')
    check(early[:CUT-48] == full[:CUT-48] and late[CUT+48:] == full[CUT+48:], 'mask')
    error = 0.
    for i, (o, f, a, b) in enumerate(zip(ordinary, full, early, late, strict=True)):
        check(all(map(math.isfinite, (o, f, a, b))), 'nonfinite')
        w = min(1., max(0., (i-CUT+48)/96))
        error = max(error, abs(a+b-o-f), abs((b-o)-w*(f-o)))
    check(error < 1e-12, 'complement')
    return error

def run_one(exe, out, seed, mode, pin):
    base = out/f'{seed}-{mode}'
    receipt, wave = base.with_suffix('.json'), base.with_suffix('.f64')
    if not receipt.exists():
        tmp = base.with_suffix('.part')
        check(not wave.exists(), 'unfinished waveform')
        with tmp.open('x') as handle:
            lines = subprocess.check_output([exe, str(seed), mode, '01', wave],
                                            timeout=15, text=True).splitlines()
            sha = hashlib.sha256(wave.read_bytes()).hexdigest()
            json.dump([pin, seed, mode, sha, lines], handle)
        tmp.rename(receipt)
    saved, num, tag, sha, lines = json.loads(receipt.read_text())
    data = wave.read_bytes()
    check((saved, num, tag) == (pin, seed, mode) and hashlib.sha256(data).hexdigest() == sha,
          'stale receipt')
    return lines, array('d', data), sha


def classify(seed, lines):
    truth_hex, rx, diag = lines
    truth = bytes.fromhex(truth_hex)
    check(len(truth) == 15-seed%2 and all(32 <= b <= 126 for b in truth), 'truth')
    state, flags, _, cpu, rss = arm(rx, '0', truth, False)
    acq, valid, wid, il, attempt, eom, end, blocks, got = flags
    constraint, votes, parity, pre, data = diag.split()
    check(int(parity) in (0, 1) and int(votes) >= 0 and
          math.isfinite(float(pre)) and math.isfinite(float(data)), 'header fields')
    target = (acq, valid, wid, il, int(constraint)) == (1, 1, 0, 1, 7)
    if state == 'E' and not target:
        state = 'W'
    at_end = end == 8*len(truth)
    if state == 'W' and at_end and len(got) == len(truth) and got != truth and target and attempt:
        state = 'T'
    errors = sum((a ^ b).bit_count() for a, b in zip(got, truth)) if len(got) == len(truth) else None
    return dict(state=state, truth=truth, got=got, errors=errors, end=end, acq=acq, target=target,
                valid=valid, attempt=attempt, blocks=blocks, cpu=cpu, rss=rss, start=float(data))


def localizes(rows):
    return (rows['dual']['state'] == rows['early']['state'] == 'E'
            and rows['full']['state'] == rows['late']['state'] == 'T'
            and rows['full']['got'] == rows['late']['got'])


def collect(exe, out, seed, pin):
    rows, waves, digests = {}, {}, []
    for mode in roster(seed):
        lines, waves[mode], sha = run_one(exe, out, seed, mode, pin)
        rows[mode] = classify(seed, lines)
        digests.append(sha)
        if mode == 'clean':
            check(rows[mode]['state'] == 'E', 'failed clean')
    check(len({r['truth'] for r in rows.values()}) == 1, 'unpaired')
    check(len(set(digests)) == len(rows), 'identical audio')
    err = check_audio(waves)
    print(seed, [(m, rows[m]['state'], rows[m]['errors'], rows[m]['end'], rows[m]['blocks'])
                 for m in MODES], 'localized', localizes(rows), 'mask', err, flush=True)
    return rows, digests


def summarize(group):
    check(len(group) == 4, 'incomplete')
    for mode in (*MODES, 'clean'):
        c = Counter()
        for rows in group:
            if mode not in rows:
                continue
            x, y = rows['dual']['state'], rows[mode]['state']
            c[x+'>'+y] += 1
            c['new_wrong'] += x not in 'WT' and y in 'WT'
            c['loss'] += x == 'E' and y != 'E'
            c['gain'] += x != 'E' and y == 'E'
            c['repair'] += x in 'WT' and y == 'E'
            for k in ('acq', 'target', 'attempt', 'valid', 'cpu'):
                c[k] += rows[mode][k]
            c['rss'] = max(c['rss'], rows[mode]['rss'])
        print(mode, dict(c))
    print('localized', sum(map(localizes, group)))


def main(exe, out, index):
    check(index in (0, 1) and not out.is_relative_to(ROOT) and not exe.is_relative_to(ROOT),
          'use private output and build paths')
    check(sys.byteorder == 'little' and array('d').itemsize == 8, 'audio format')
    out.mkdir(mode=0o700, exist_ok=True)
    pin = identity() + ':' + hashlib.sha256(exe.read_bytes()).hexdigest()
    seen = set()
    for g in range(index+1):
        group = []
        for seed in range(FIRST+4*g, FIRST+4*g+4):
            if g < index:
                check(all((out/f'{seed}-{m}.json').exists() for m in roster(seed)), 'initial required')
            rows, digests = collect(exe, out, seed, pin)
            check(not seen.intersection(digests), 'wave reuse')
            seen.update(digests)
            group.append(rows)
        if g == index:
            summarize(group)


if __name__ == '__main__':
    if len(sys.argv) == 3 and sys.argv[1] == 'build':
        dest = Path(sys.argv[2]).resolve()
        check(not dest.is_relative_to(ROOT), 'use private build path')
        dest.mkdir(mode=0o700)
        build(dest)
    else:
        main(Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve(), int(sys.argv[3]))
