# SPDX-License-Identifier: GPL-3.0-or-later
"""ID05. Paired isolated re-read after a checksum-valid unused WID 0 field."""
from array import array
from collections import Counter, namedtuple
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

import cw05 as c
from cw01_stock import ROOT, HERE, check
from cw02 import build, replace, digest, pin
from cw07 import superposition

FILES = c.FILES + ('cw01_stock.py', 'cw07.py', 'id05.py', 'id05_main.inc', 'id05_gate.inc')
Obs = namedtuple('Obs', 'cpu rss tried passed raw frames r')
MODES = ('dual', 'early', 'late', 'full')
BASES = (26126900, 26127000)


def header():
    rx = (ROOT/'third_party/m110-modem/src/m110d/appd_rx.h').read_text()
    anchor = '    explicit AppDRx(RxOptions o) : opt_(o) {}'
    rx = replace(rx, anchor, anchor+'''
    struct Frame05 { long m; int count, raw; };
    std::vector<Frame05> id05_frames;
    int id05_raw = -1;
    bool id05_enable = false, id05_record = false, id05_tried = false, id05_pass = false;''')
    rx = replace(rx, '            if (read_checked_preamble(lk, rt)) { r = rt; return true; }',
                 (HERE/'id05_gate.inc').read_text())
    for anchor, extra in (
            ('            bool ok = count_from_bits(b, cnt);', '            int raw05 = 0;'),
            ('                for (int d = 0; d < 4; d++) wid_sc[s][d] += sc[d];',
             '                if (id05_record) raw05 = raw05*4+int(std::max_element(sc, sc+4)-sc);'),
            ('            seen.push_back({sf, cnt});',
             '            if (id05_record) id05_frames.push_back({m, cnt, raw05});')):
        rx = replace(rx, anchor, anchor+'\n'+extra)
    return rx


def compile_test(out):
    def transform(source):
        (out/'m110d/appd_rx.h').write_text(header())
        base, _ = source.split('    const auto prefix = audio.size();')
        base = replace(base, 'burst(const std::string& payload, int wid) {',
                       'burst(const std::string& payload, int wid, int kLongInterleaver, int kPreambleFrames) {')
        base = replace(base, 'burst(truth, mode == "other" || mode == "othercw")',
                       'burst(truth, int(mode == "us"), mode == "us" ? 0 : 1, mode == "one" ? 1 : 3)')
        base = replace(base, 'mode == "clean" ? tx', 'mode == "cut" ? tx')
        prev = (HERE/'cw05.inc').read_text()
        printer = prev[prev.index('    auto print ='):prev.index('    print(0, 0, base);')]
        return base+printer+(HERE/'id05_main.inc').read_text()
    build(out, transform=transform, sources=FILES)


def roster(group):
    check(group in (0, 1), 'group')
    for i in range(4, 8):
        modes = MODES + ('one', 'us', 'cut', 'nullcw' if i % 2 else 'null')
        for j, mode in enumerate(modes):
            yield BASES[group]+i, mode, '10' if (i+j) % 2 else '01'


def agree(frames, raw):
    return (raw == 17 and len(frames) >= 2 and frames[-1][1] == 0
            and all(v == 17 and m+n == frames[-1][0] for m, n, v in frames)
            and all(a[0] < b[0] for a, b in zip(frames, frames[1:])))


def parse(line, side):
    arm, cpu, rss, tried, passed, raw, count, *data = line.split()
    n = int(count)
    check(arm == side and 0 <= n <= 63 and len(data) == 3*n+18, 'receipt shape')
    frames = [tuple(map(int, data[i:i+3])) for i in range(0, n*3, 3)]
    check(all(-31 <= m <= 31 and 0 <= q <= 31 and 0 <= w < 1024 for m, q, w in frames),
          'invalid field')
    x = Obs(int(cpu), int(rss), int(tried), int(passed), int(raw), frames,
            c.parse(' '.join(data[n*3:])))
    check(min(x.cpu, x.rss) > 0 and x.tried in (0, 1) and x.passed == agree(frames, x.raw)
          and ((0 <= x.raw < 1024) if n else x.raw == -1) and (x.tried or not n)
          and not (x.r.shift or x.r.mask), 'receipt flags')
    return x


def outcome(r, truth, mode):
    if not r.eom:
        return 'M'
    target = (1, 0) if mode == 'us' else (0, 1)
    if (r.ok and r.k == 7 and (r.wid, r.il) == target
            and r.got == truth and r.end == 8*len(truth)):
        return 'E'
    return 'W'


def assess(mode, truth, a, b):
    x, y = a.r, b.r
    eligible = (x.acq and x.shape == 'nine-fixed' and x.ok and x.raw == 0
                and (x.wid, x.il, x.k) == (0, 0, 7) and x.votes >= 2)
    check(not a.tried and (not b.tried or eligible), 'outside scope')
    if b.tried:
        check(not (x.attempt or x.blocks or x.got or x.eom) and mode in MODES, 'protected retry')
    if b.passed:
        check(c.target(y) and y.raw == 17 and y.votes == len(b.frames)
              and y.lock == x.lock and y.shape == x.shape and y.attempt, 'candidate header')
    else:
        check(x == y, 'bypass changed')
    if mode.startswith('null'):
        check(not (x.ok or x.attempt or x.eom), 'noise activation')
        return 'noise'
    if mode == 'cut':
        check(not x.eom, 'cut end')
        return 'cut'
    pair = outcome(x, truth, mode)+outcome(y, truth, mode)
    check(pair in ('EE', 'WW', 'MM', 'ME'), 'new wrong or exact loss')
    check(mode in MODES or pair == 'EE', 'positive control')
    return pair


def receipt(out, key, n, mode, order, verify, seen):
    dest = out/f'{n}-{mode}'
    if not verify and not dest.exists():
        with TemporaryDirectory(dir=out) as td:
            stage = Path(td)/'row'
            stage.mkdir()
            wave = stage/'wave'
            proc = subprocess.run([out/'pair', str(n), mode, order, wave], check=True,
                                  capture_output=True, text=True, timeout=20)
            check(not proc.stderr, 'stderr')
            row = [key, n, mode, order, digest(wave), proc.stdout.splitlines()]
            (stage/'row.json').write_text(json.dumps(row))
            os.rename(stage, dest)
    k, seed, exposure, sides, sha, lines = json.loads((dest/'row.json').read_text())
    path = dest/'wave'
    check((k, seed, exposure, sides) == (key, n, mode, order)
          and digest(path) == sha and sha not in seen, 'identity')
    seen.add(sha)
    info, first, second = lines
    payload, count = info.split()
    truth = bytes.fromhex(payload)
    check(path.stat().st_size == 8*int(count) and len(truth) == 15-n%2, 'input')
    obs = {s: parse(line, s) for s, line in zip(order, (first, second))}
    return truth, path, obs['0'], obs['1']


def run_group(out, group, key, seen, verify):
    total, signals, payloads, gains = Counter(), {}, {}, set()
    for n, mode, order in roster(group):
        truth, path, a, b = receipt(out, key, n, mode, order, verify, seen)
        check(payloads.setdefault(n, truth) == truth, 'unpaired payload')
        if mode in MODES:
            samples = array('d')
            samples.frombytes(path.read_bytes())
            signals.setdefault(n, {})[mode] = samples
        pair = assess(mode, truth, a, b)
        if pair == 'ME':
            gains.add(n)
        total['pairs'] += 1
        total[('primary_' if mode in MODES else 'control_')+pair] += 1
        total['eligible'] += int(a.r.shape == 'nine-fixed' and a.r.ok and a.r.raw == 0 and a.r.votes >= 2)
        total['tried'] += b.tried
        total['passed'] += b.passed
        total['stock_ns'] += a.cpu
        total['trial_ns'] += b.cpu
        total['peak_kib'] = max(total['peak_kib'], a.rss, b.rss)
        print(n, mode, pair, a.r.lock, a.r.raw, a.r.votes, a.r.ok, a.r.attempt,
              len(a.r.got), b.tried, b.raw, b.frames, flush=True)
    check(len(signals) == len(set(payloads.values())) == 4 and total['pairs'] == 32, 'coverage')
    for cases in signals.values():
        superposition(cases)
    print(group, dict(total), sorted(gains), flush=True)
    return bool(gains)


def collect(out, group, verify):
    check(group in (0, 1), 'group')
    key = pin(out, FILES)
    check(key == (out/'pin').read_text(), 'build changed')
    seen = set()
    for g in range(group+1):
        if not run_group(out, g, key, seen, verify or g < group):
            print('HOLD: insufficient independent gain')
            return False
    return True


if __name__ == '__main__':
    dest = Path(sys.argv[1]).resolve()
    check(not dest.is_relative_to(ROOT), 'external directory')
    if sys.argv[2] == 'build':
        check(not dest.exists(), 'fresh build required')
        compile_test(dest)
    else:
        check(sys.argv[3:] in ([], ['--verify']), 'arguments')
        if not collect(dest, int(sys.argv[2]), bool(sys.argv[3:])):
            sys.exit(3)
