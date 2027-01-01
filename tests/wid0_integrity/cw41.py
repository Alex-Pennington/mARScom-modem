# SPDX-License-Identifier: GPL-3.0-or-later
"""CW41. Test whether separated activity can unlock the unchanged CW40 retry."""
from array import array
from collections import Counter
from dataclasses import dataclass
import json
import math
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

from cw01_stock import ROOT, HERE, PINS, check
from cw02 import digest, pin, replace
from cw06 import alternative
import cw18
import cw30
import cw37
import cw39
import cw40

FILES = cw40.FILES + ('cw41.py',)
GROUPS = ((26137004, 26137104), (26137204, 26137304))
SPLIT = {'split': 'third', 'splitdip': 'combined', 'splitnoise': 'nullcw'}
MODES = (*cw30.MODES, *SPLIT)
SIGNALS = (*cw39.SIGNALS, 'split', 'splitdip')
LO, HI = 12928, 18048
SOURCE = 'c0518f00144236bc40e60e6c83e5d3612e755624ef123f3b2bfd3bea86438d89'
HEADER = '05cd1bbba21b56ccc4e3e83cd87b3d586660c3b854e33f483418e22a825fd711'


def build(out, base, observer, source):
    check(not out.exists() and not out.is_relative_to(ROOT), 'external build')
    for folder, files, hashes in [
            (source, cw40.cw29.cw08.FILES, cw40.cw29.cw23.cw15.OBSERVER),
            (observer, cw18.FILES, cw40.cw29.cw19.SHADOW),
            (base, cw40.FILES, {'main.cpp': SOURCE, 'm110d/appd_rx.h': HEADER})]:
        check(not folder.is_relative_to(ROOT) and (folder/'pin').read_text() == pin(folder, files), 'pin')
        for name, sha in hashes.items():
            check(digest(folder/name) == sha, name)
    for path, sha in PINS.items():
        def git(*args):
            return subprocess.check_output(['git', '-C', ROOT, *args], text=True).strip()
        check(git('rev-parse', 'HEAD:'+path) == sha and not git('status', '--porcelain', '--', path), path)
    # Only modify the generator. '-' uses the same short sweep plus a separate tone.
    main = (base/'main.cpp').read_text()
    main = replace(main, 'if (argc != 5 || (order != "01" && order != "10")) return 2;',
                   'if (argc != 5) return 2;')
    anchor = '            const int span = order == "10" ? 10240 : 5120;'
    main = replace(main, anchor, anchor+'''
            if (order == "-") for (int i = 0; i < 5120; ++i) {
                const double edge = std::min({1., i/96., (5119-i)/96.});
                const int j = 12928+i;
                audio[j] += edge*amp*std::cos(.71+cw01::tau*2270.*j/kSampleRate);
            }''')
    out.mkdir(mode=0o700)
    (out/'main.cpp').write_text(main)
    tree = ROOT/'third_party/m110-modem/src'
    subprocess.run(['g++', '-O2', '-ffp-contract=off', '-std=c++17', '-static', '-pthread',
                    '-I'+str(base), '-I'+str(observer), '-I'+str(source), '-I'+str(tree), '-I'+str(HERE),
                    out/'main.cpp', '-o', out/'pair'], check=True, timeout=70)
    (out/'pin').write_text(pin(out, FILES))


def tone(j):
    return min(1., (j-LO)/96., (HI-1-j)/96.)*math.cos(.71+math.tau*2270*j/9600)


def separated(w):
    # Independently infer the amplitude from the unchanged short noise twin.
    j = 19200
    f = 1638+120*j/31231
    amplitude = (w['briefnoise'][j]-w['null'][j])/math.cos(2.92+math.tau*f*j/9600)
    check(math.isfinite(amplitude) and amplitude > 0, 'amplitude')
    for left, right in zip(('brief', 'briefdip', 'briefnoise'), SPLIT, strict=True):
        a, b = w[left], w[right]
        check(len(a) == len(b) == 31232 and a[:LO] == b[:LO] and a[HI:] == b[HI:],
              'changed outside tone')
        for j in range(LO, HI):
            check(abs(b[j]-a[j]-amplitude*tone(j)) < 1.e-11, 'tone difference')


def run_length(records, start, lo, hi):
    # Entire 512-sample windows inside the target interval. Exclude transitions.
    bins = {}
    for line in records[:-2]:
        n, t, k, hit = map(int, line.split())
        if lo+256 <= start+t <= hi-256 and t % 256 == 0:
            bins[n, t] = k if hit else None
    last = None
    current = best = 0
    for t in sorted(t for n, t in bins if n == 512):
        a, b = bins[256, t], bins[512, t]
        if a is None or b is None or abs(2*a-b) > 2:
            last, current = None, 0
        else:
            current = current+1 if last is not None and abs(b-last) <= 1 else 1
            last = b
            best = max(best, current)
    return best


@dataclass(frozen=True)
class Evidence:
    pair: str
    active: bool
    weak_run: int
    early_run: int
    signature: tuple | None


def evidence(pair, truth, lines, records):
    mask, _, active, _, _ = cw18.evidence(records)
    x = cw40.cw29.cw08.c.parse(lines[1])
    start = math.floor(x.data)
    signature = None
    if pair in ('MM', 'ME') and lines[3] == 'prefix 1' and x.blocks == 2 and x.got == truth[:10]:
        words = [s.split() for s in lines[8:] if s.startswith('0 ')]
        views = [alternative(s)[2] for s in lines[4:6]]
        rejected = words[-1]
        if (rejected[3] == '1' and rejected[4] != rejected[5] and
                all(v.eom and v.end == 120 and v.got == truth and v.raw == 17 for v in views)):
            # Match native identity, all rejected hard decisions and both local decoded strings.
            signature = (x, mask, *rejected[4:], *lines[4:6])
    return Evidence(pair, active, run_length(records, start, 19072, 24192),
                    run_length(records, start, LO, HI), signature)


def contrast(rows):
    check(set(rows) == set(SIGNALS), 'missing signal')
    short, split, full = (rows[k] for k in ('briefdip', 'splitdip', 'combined'))
    return (short.pair == 'MM' and split.pair == full.pair == 'ME'
            and not short.active and split.active and full.active
            and short.signature is not None and short.signature == split.signature
            and full.signature is not None
            and min(short.weak_run, split.weak_run, split.early_run) >= 8 and short.early_run < 8
            and all(rows[k].pair == 'EE' for k in ('dual', 'dip', 'third', 'brief', 'split')))


def capture(folder, build, key, n, m):
    args = (SPLIT[m], '-') if m in SPLIT else cw39.args(m)
    with TemporaryDirectory(dir=folder.parent) as tmp:
        stage = Path(tmp)/'row'
        stage.mkdir()
        wave = stage/'wave'
        p = subprocess.run([build/'pair', str(n), *args, wave], check=True,
                           text=True, capture_output=True, timeout=20)
        row = [key, n, m, digest(wave), p.stdout.splitlines(), p.stderr.splitlines()]
        (stage/'row.json').write_text(json.dumps(row))
        os.rename(stage, folder)


def collect(out, build, group, verify):
    check(group in range(len(GROUPS)) and not out.is_relative_to(ROOT)
          and not build.is_relative_to(ROOT), 'scope')
    key = pin(build, FILES)
    check((build/'pin').read_text() == key, 'build')
    if not verify:
        out.mkdir(mode=0o700, exist_ok=True)
    seen, messages = set(), {}
    for g in range(group+1):
        totals = Counter()
        for n in GROUPS[g]:
            rows, waves = {}, {}
            for m in MODES:
                folder = out/f'{n}-{m}'
                if g == group and not verify and not folder.exists():
                    capture(folder, build, key, n, m)
                h, lines, records = cw39.receipt(folder, key, n, m, seen, messages)
                print(n, m, end=' ', flush=True)
                pair, t = cw40.score(n, SPLIT.get(m, m), h, lines, records, False)
                if m in SIGNALS:
                    row = evidence(pair, messages[n], lines, records)
                    rows[m] = row
                    print('support', row.active, row.weak_run, row.early_run, row.signature is not None)
                    check(pair in ('MM', 'ME', 'EE'), 'native wrong')
                    totals[pair] += 1
                if m not in ('clean', 'other', 'cut'):
                    waves[m] = array('d', (folder/'wave').read_bytes())
                totals['rss'] = max(totals['rss'], t['rss'])
                for k in ('records', 'base_ns', 'extra_ns', 'scan_ns', 'prevented'):
                    totals[k] += t[k]
            cw37.verify_inputs(waves)
            separated(waves)
            totals['matched'] += int(contrast(rows))
        print(g, dict(totals), flush=True)
        check(totals['records'] == 30 and totals['EE']+totals['ME']+totals['MM'] == 16 and
              0 <= 2*(totals['scan_ns']+totals['extra_ns']) <= totals['base_ns']
              and 0 < totals['rss'] <= 65536, 'coverage or cost')
        if not totals['matched']:
            return False
    return True


if __name__ == '__main__':
    if sys.argv[1] == 'build':
        check(len(sys.argv) == 6, 'build args')
        build(*(Path(p).resolve() for p in sys.argv[2:]))
    else:
        check(len(sys.argv) == 5 and sys.argv[1] in ('run', 'verify'), 'usage')
        if not collect(Path(sys.argv[2]).resolve(), Path(sys.argv[3]).resolve(),
                       int(sys.argv[4]), sys.argv[1] == 'verify'):
            sys.exit(3)
