# SPDX-License-Identifier: GPL-3.0-or-later
"""Recreate the Pi waveform manifest, then check named cases with stock headers."""
import hashlib
import json
import math
from collections import Counter
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
EXPECTED = 'fbdd73026b47f2106a67ba67cdcfbb962429719f64af52eb3d1b1d5903a070dd'
PINS = {
    'third_party/m110-modem/src/m110d': '6bac8a90f66ceb6035023f95cac16c25505a1010',
    'third_party/m110-modem/src/channel/appe_channel.h': '132259b6e90a07579eff7809936d12fa7ce72566',
    'third_party/m110-modem/test/110d/wid0_ber_fixture.cpp': 'a6e502ad3cb185ab0e3957d02a26da2cb505730a',
    'tests/wid0_integrity/cw01.h': '6f853013c7c740b4efa257cc596eb732df02590a',
}
GAINS = (5, 7, 10, 26, 28, 29, 31)


def check(ok, why):
    if not ok:
        raise ValueError(why)


def build(out):
    def git(*args):
        return subprocess.check_output(['git', '-C', ROOT, *args], text=True).strip()
    for path, sha in PINS.items():
        check(git('rev-parse', 'HEAD:'+path) == sha, path)
        check(not git('status', '--porcelain', '--', path), 'modified '+path)
    out.mkdir(mode=0o700)
    tree = ROOT/'third_party/m110-modem'
    channel = (tree/'src/channel/appe_channel.h').read_text()
    original = 'return cd(normal(), normal()) * std::sqrt(0.5);'
    check(channel.count(original) == 1, 'channel draw order')
    (out/'channel').mkdir()
    (out/'channel/appe_channel.h').write_text(channel.replace(
        original, 'double im = normal(); double re = normal(); return cd(re, im) * std::sqrt(0.5);'))
    tx = (tree/'test/110d/wid0_ber_fixture.cpp').read_text().split('int main(')[0]
    tx = tx.replace('#include "io/wav_file.h"', '').replace('m110a::sample_t', 'double')
    for a, b in [('kLongInterleaver = 3;', 'kLongInterleaver = 1;'),
                 ('kPreambleFrames = 20;', 'kPreambleFrames = 3;')]:
        check(tx.count(a) == 1, a)
        tx = tx.replace(a, b)
    (out/'main.cpp').write_text(tx+'\n'+(HERE/'cw01_stock.cpp').read_text())
    subprocess.run(['g++', '-O2', '-ffp-contract=off', '-std=c++17', '-static', '-pthread',
                    '-I'+str(tree/'src'), '-I'+str(HERE), out/'main.cpp', '-o', out/'check'],
                   check=True, timeout=90)


def roster():
    yield 'smoke', 26124400, 'clean'
    for seed in [26124102, 26124205]:
        for mode in ['cw', 'dual']:
            yield f'{mode}-{seed}', seed, mode
    for i in range(52):
        seed = 26124300+i
        modes = ('cw', 'dual', 'sweep') if i < 32 else (
            'clean' if i < 36 else 'null' if i < 44 else 'nullcw',)
        for mode in modes:
            yield f'{mode}-{seed}', seed, mode


def selected(i, mode):
    return ((mode in ('cw', 'dual') and i in GAINS) or (mode == 'sweep' and i in (28, 31))
            or (mode == 'clean' and i == 32) or (mode.startswith('null') and 36 <= i < 52))


def capture(out):
    for task, seed, mode in roster():
        path = out/(task+'.json')
        if path.exists():
            check(json.loads(path.read_text())[:3] == [task, seed, mode], 'row identity')
            continue
        order = '10' if (seed+int(mode == 'dual'))%2 else '01'
        if not selected(seed-26124300, mode):
            order = '-'
        with TemporaryDirectory(dir=out) as work:
            wave = Path(work)/'wave'
            proc = subprocess.run([out/'check', str(seed), mode, order, wave], text=True,
                                  capture_output=True, check=True, timeout=30)
            digest = hashlib.sha256(wave.read_bytes()).hexdigest()
            tmp = Path(work)/'row'
            tmp.write_text(json.dumps([task, seed, mode, digest, proc.stdout.splitlines()]))
            tmp.rename(path)


def arm(line, number, truth, noise):
    tag, *values, payload = line.split(' ')
    check(tag == number and len(values) == 11, 'arm identity')
    fit, acq, valid, wid, il, attempt, eom, end, blocks, cpu, peak = map(int, values)
    check(min(cpu, peak) > 0 and blocks >= 0 and (not fit or number == '1'), 'arm counters')
    check(all(x in (0, 1) for x in (acq, valid, attempt, eom)), 'binary flags')
    check(end >= 0 if eom else end == -1, 'marker')
    got = bytes.fromhex(payload)
    if noise:
        check(not (valid or attempt or blocks or got or eom), 'noise escalation')
    exact = not noise and got == truth and end == 8*len(truth) and (
        acq, valid, wid, il, attempt, eom) == (1, 1, 0, 1, 1, 1)
    state = 'E' if exact else 'W' if eom else 'M'
    return state, (acq, valid, wid, il, attempt, eom, end, blocks, got), fit, cpu, peak


def score(row, *, aggregate=False):
    task, seed, mode, digest, lines = row
    i = seed-26124300
    check(selected(i, mode) and task == f'{mode}-{seed}', 'not a selected input')
    check(len(lines) == 3, 'incomplete result')
    truth = bytes.fromhex(lines[0])
    check(len(truth) == 15-seed%2, 'payload length')
    order = '10' if (seed+int(mode == 'dual'))%2 else '01'
    check(''.join(x[0] for x in lines[1:]) == order, 'arm order')
    noise = mode.startswith('null')
    (old, a, _, ca, pa), (new, b, fit, cb, pb) = [
        arm(line, tag, truth, noise and not aggregate) for line, tag in zip(sorted(lines[1:]), '01', strict=True)]
    if mode in ('cw', 'nullcw'):
        check(abs(fit - (501370+283710*(i%8))) <= 3, 'tone fit outside 0.003 Hz')
    else:
        check(not fit and a == b, 'control changed')
    if not noise:
        check(a[0] and b[0], 'signal acquisition')
    pair = old+new
    target = {'cw': 'WE' if i == 26 else 'ME', 'dual': 'EE', 'sweep': 'WW',
              'clean': 'EE', 'null': 'MM', 'nullcw': 'MM'}[mode]
    check(pair == target, task+' '+pair+' differs from report')
    if old == 'W':
        check(len(a[-1]) == len(truth) and a[6] == 8*len(truth), 'wrong length or EOM')
        errors = [(x ^ y).bit_count() for x, y in zip(truth, a[-1], strict=True)]
        check(sum(errors) == {26: 21, 28: 18, 31: 17}[i], 'wrong-bit count')
        if i == 26:
            check(sum(errors[5:10]) == 21 and a[6] == b[6], 'wrong word or moved marker')
    return (mode, pair, a[0], b[0], ca, cb, max(pa, pb), lines[0])


def audit(rows):
    seen, manifest, twins = set(), [], {}
    counts = Counter()
    exceptions = []
    for row, expected in zip(rows, roster(), strict=True):
        task, seed, mode, digest, lines = row
        check((task, seed, mode) == expected and digest not in seen, 'missing or duplicate task')
        seen.add(digest)
        manifest.append(task+' '+digest+'\n')
        if not selected(seed-26124300, mode):
            check(not lines, 'unexpected decode')
            continue
        if mode.startswith('null'):
            # Collect every failure before rejecting. No credit for these records.
            check(len(lines) == 3 and len(bytes.fromhex(lines[0])) == 15-seed%2, 'noise record')
            order = '10' if seed%2 else '01'
            check(''.join(x[0] for x in lines[1:]) == order, 'noise order')
            for name, line in zip('01', sorted(lines[1:]), strict=True):
                _, f, _, _, _ = arm(line, name, b'', False)
                acq, valid, wid, il, attempt, eom, end, blocks, got = f
                if valid or attempt or blocks or got or eom:
                    exceptions.append(dict(task=task, arm=name, valid=valid, wid=wid, il=il,
                                           attempt=attempt, blocks=blocks, size=len(got), eom=eom))
        _, pair, a, b, ca, cb, peak, truth = score(row, aggregate=True)
        check(twins.setdefault(seed, truth) == truth, 'unmatched truth')
        counts[mode+'_'+pair] += 1
        counts[mode+'_lock_'+str(a)+str(b)] += 1
        counts['stock_ns'] += ca
        counts['trial_ns'] += cb
        counts['peak_kib'] = max(counts['peak_kib'], peak)
        counts['decoded'] += 1
    fingerprint = hashlib.sha256(''.join(sorted(manifest)).encode()).hexdigest()
    check(len(seen) == 121 and fingerprint == EXPECTED, 'input manifest mismatch')
    check(counts['decoded'] == 33, 'coverage')
    return dict(counts, manifest=fingerprint, exceptions=exceptions)


def verify(rows):
    result = audit(rows)
    check(not result['exceptions'], 'noise escalation')
    return result


def stats():
    # Exact two-sided sign test, conditional on discordance. No seed pooling.
    def tail(k, p):
        return sum(math.comb(32, j)*p**j*(1-p)**(32-j) for j in range(k+1))

    def quantile(k, q):
        low, high = 0., 1.
        for _ in range(64):
            p = (low+high)/2
            if tail(k, p) < q:
                high = p
            else:
                low = p
        return (low+high)/2
    return dict(sign_p=2/2**7, gain95=[quantile(6, .975), quantile(7, .025)],
                loss95=[0., quantile(0, .025)])


def report(out):
    rows = [json.loads((out/(task+'.json')).read_text()) for task, _, _ in roster()]
    result = audit(rows)
    print(json.dumps(result, sort_keys=True))
    print('Reported 7 gains, 0 losses in 32:', stats())
    check(not result['exceptions'], 'noise escalation')


if __name__ == '__main__':
    directory = Path(sys.argv[1]).resolve()
    build(directory)
    capture(directory)
    report(directory)
