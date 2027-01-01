# SPDX-License-Identifier: GPL-3.0-or-later
"""ID03. Probe availability at the actual sample centres, test build only."""
from collections import Counter, namedtuple
import json
import math
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

import cw05 as c
from cw01_stock import ROOT, HERE, check
from cw02 import build, replace, pin, digest

FILES = c.FILES + ('cw01_stock.py', 'id03.py', 'id03_main.inc', 'id03_gate.inc')
MODES = {'zero': (0, 1), 'one': (0, 1), 'short': (1, 1), 'us': (1, 0),
         'three': (3, 2), 'null': None}
SIZES = dict(edge=10752, half=10816, last=10876, past=10896)
Obs = namedtuple('Obs', 'size cpu rss early emitted waits tracks wait track last need skip r')


def compile_test(out):
    def transform(source):
        rx = (ROOT/'third_party/m110-modem/src/m110d/appd_rx.h').read_text()
        rx = replace(rx, 'struct RxOptions {', '''
inline thread_local double id03_last = -1;
inline thread_local int id03_wait = 0, id03_track = 0;
struct RxOptions {
    bool id03_guard = false;''')
        before = '        r.bits_per_sym = wp->bits_per_sym;'
        rx = replace(rx, before, (HERE/'id03_gate.inc').read_text()+before)
        track = '        track_probes(U, K, probe, probe_b, recs, w, ip->frames, local);'
        rx = replace(rx, track, '        ++id03_track;\n'+track)
        (out/'m110d/appd_rx.h').write_text(rx)

        base, _ = source.split('    const auto prefix = audio.size();')
        base = replace(base, '#include "m110d/appd_rx.h"', '#include "m110d/appd_stream.h"')
        base = replace(base, 'burst(const std::string& payload, int wid) {',
                       'burst(const std::string& payload, int wid, int kLongInterleaver, int kPreambleFrames) {')
        base = replace(base, 'burst(truth, mode == "other" || mode == "othercw")',
                       'burst(truth, mode == "three" ? 3 : int(mode == "short" || mode == "us"), '
                       'mode == "three" ? 2 : mode == "us" ? 0 : 1, mode == "one" ? 1 : 3)')
        base = replace(base, 'mode == "clean" ? tx', 'mode != "null" && seed < 26126002 ? tx')
        prev = (HERE/'cw05.inc').read_text()
        printer = prev[prev.index('    auto print ='):prev.index('    print(0, 0, base);')]
        return base+printer+(HERE/'id03_main.inc').read_text()
    build(out, transform=transform, sources=FILES)


def roster():
    for n in range(26126000, 26126004):
        for i, m in enumerate(MODES):
            yield n, m, '10' if (n+i) % 2 else '01'


def parse(line, name, arm, size):
    tag, side, *data = line.split()
    check((tag, side) == (name, arm) and len(data) == 30, 'arm')
    x = Obs(*map(int, data[:9]), float(data[9]), *map(int, data[10:12]), c.parse(' '.join(data[12:])))
    check(x.size == size and min(x.cpu, x.rss) > 0 and math.isfinite(x.last)
          and min(x.early, x.emitted, x.waits, x.tracks, x.wait, x.track) >= 0
          and x.need in (0, 1) and x.skip in (0, 1)
          and not (x.r.shift or x.r.mask), 'metadata')
    return x


def compare(mode, name, truth, a, b):
    x, y = a.r, b.r
    counts = Counter(pairs=1, stock_ns=a.cpu, trial_ns=b.cpu)
    check(a.size == b.size and not a.wait and not a.skip and not a.waits, 'stock')
    check((x[:9], x[13:17]) == (y[:9], y[13:17]), 'header changed')
    if name == 'stream':
        check(not a.early and not b.early and a.emitted == b.emitted == 1, 'stream emission')
        check(a.tracks == b.waits and b.tracks == 0 and b.wait == b.waits
              and b.track > 0 and a.track == b.track+b.wait, 'stream handoff')
        counts['early_guard'] = b.waits
    else:
        check(not any(z.early or z.emitted or z.tracks or z.waits for z in (a, b)), 'file')
        check(a.last == b.last, 'probe moved')
        absent = bool(a.track and (x.data < 0 or a.last > a.size-1))
        check(a.track <= 1 and b.wait == b.skip == int(absent)
              and b.track == a.track-b.wait, 'did not bypass actual tracking')
        if absent:
            check(x.attempt and not (x.blocks or x.got or x.eom) and a.need and b.need
                  and y == x._replace(attempt=0), 'unsafe wait')
            counts['avoided'] = 1
            counts[name+'_avoided'] = 1
        if name in SIZES:
            check(a.track == 1 and x.attempt and not (x.eom or x.got or x.blocks)
                  and a.need and b.need, 'partial')
            if name in ('edge', 'half', 'last'):
                check(absent, 'cut unexpectedly supported')
            if name == 'past':
                check(not absent, 'complete probe blocked')
    if not b.skip:
        check(x == y and a.need == b.need, 'output changed')
    if mode == 'null':
        check(not (x.ok or y.ok or x.attempt or y.attempt or x.eom or y.eom), 'noise')
        counts['noise'] = 1
    else:
        check(x.ok and (x.wid, x.il) == MODES[mode] and x.k == 7, 'expected header')
        if name in ('full', 'stream'):
            check(x.attempt and x.eom and y.eom and x.end == 8*len(truth)
                  and x.got == y.got == truth and not b.skip, 'not exact')
            counts[name+'_exact'] = 1
    return counts


def audit(n, mode, order, lines):
    payload, size = lines[0].split()
    size, truth = int(size), bytes.fromhex(payload)
    check(len(truth) == 15-n%2 and size > 0, 'fixture')
    names = ['full'] + ([*SIZES, 'stream'] if mode == 'three' else [])
    check(len(lines) == 1+2*len(names), 'pair count')
    total = Counter()
    for i, name in enumerate(names):
        pair = {arm: parse(lines[1+2*i+j], name, arm, SIZES.get(name, size))
                for j, arm in enumerate(order)}
        a, b = pair['0'], pair['1']
        print(n, mode, name, a.size, a.r.data, a.last, a.track, b.track, b.wait,
              b.waits, b.r.eom, b.r.end, flush=True)
        total.update(compare(mode, name, truth, a, b))
        total['peak'] = max(total['peak'], a.rss, b.rss)
    return total


def collect(out, verify):
    key = pin(out, FILES)
    check((out/'pin').read_text() == key, 'changed build')
    seen = set()
    total = Counter()
    for n, m, order in roster():
        path = out/f'{n}-{m}.json'
        if not verify and not path.exists():
            with TemporaryDirectory(dir=out) as temp:
                wave = Path(temp)/'wave'
                proc = subprocess.run([out/'pair', str(n), m, order, wave], check=True,
                                      capture_output=True, text=True, timeout=32)
                lines = proc.stdout.splitlines()
                check(not proc.stderr and int(lines[0].split()[1])*8 == wave.stat().st_size, 'wave')
                tmp = path.with_suffix('.part')
                with tmp.open('x') as f:
                    json.dump([key, n, m, order, digest(wave), lines], f)
                tmp.rename(path)
        k, seed, mode, side, h, lines = json.loads(path.read_text())
        check((k, seed, mode, side) == (key, n, m, order) and len(bytes.fromhex(h)) == 32
              and h not in seen, 'identity')
        seen.add(h)
        group = audit(n, m, order, lines)
        total['peak'] = max(total['peak'], group.pop('peak'))
        total.update(group)
    check((len(seen), total['pairs'], total['full_exact'], total['stream_exact'],
           total['avoided'], total['noise']) == (24, 44, 20, 4, 12, 4), 'coverage')
    print(dict(total))


if __name__ == '__main__':
    dest = Path(sys.argv[1]).resolve()
    check(not dest.is_relative_to(ROOT), 'external results only')
    action = sys.argv[2]
    check(action in ('build', 'run', 'verify'), 'action')
    if action == 'build':
        check(not dest.exists(), 'fresh directory required')
        compile_test(dest)
    else:
        collect(dest, action == 'verify')
