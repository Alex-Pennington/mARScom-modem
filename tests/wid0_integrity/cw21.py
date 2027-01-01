# SPDX-License-Identifier: GPL-3.0-or-later
"""CW21. Observe a rejected word in two copies, without delivering either."""
from array import array
from collections import Counter
import json
import math
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

from cw01_stock import ROOT, HERE, PINS, check
from cw02 import digest, pin, replace
import cw08
import cw15
import cw18

import cw19
from cw19 import PRIMARY

import cw20
from cw06 import alternative, trace

FILES = cw20.FILES + ('cw21_views.inc', 'cw21.py')
SEEDS = (26129504, 26129704, 26129804)
BASE = cw20.BASE


def build(out, driver, observer, source):
    check(not driver.is_relative_to(ROOT) and digest(driver/'main.cpp') == BASE
          and (driver/'pin').read_text() == pin(driver, cw19.FILES), 'driver')
    check(not out.exists() and not any(x.is_relative_to(ROOT) for x in (observer, source)), 'build')
    for directory, files, hashes in [(source, cw08.FILES, cw15.OBSERVER),
                                     (observer, cw18.FILES, cw19.SHADOW)]:
        check((directory/'pin').read_text() == pin(directory, files), 'pin')
        for name, sha in hashes.items():
            check(digest(directory/name) == sha, name)
    for path, sha in PINS.items():
        def git(*args):
            return subprocess.check_output(['git', '-C', ROOT, *args], text=True).strip()
        check(git('rev-parse', 'HEAD:'+path) == sha and not git('status', '--porcelain', '--', path), path)
    out.mkdir(mode=0o700)
    (out/'m110d').mkdir()
    h = (observer/'m110d/appd_rx.h').read_text()
    anchor = '    bool cw06_retry(const RxResult& stock, Cw06Trial (&arms)[2]) {'
    h = replace(h, anchor, (HERE/'cw21_views.inc').read_text()+'\n'+anchor)
    (out/'m110d/appd_rx.h').write_text(h)
    main = (driver/'main.cpp').read_text()
    main = replace(main, '    receiver.observe18(stock);', """    receiver.observe18(stock);
    AppDRx::Cw06Trial test[2];
    receiver.cw21_views(stock, test);""")
    main = replace(main, '    print(0, 0, stock);', """    print(0, 0, stock);
    for (const auto& a : test) print(a.hits, a.windows, a.decoded);""")
    (out/'main.cpp').write_text(main)
    tree = ROOT/'third_party/m110-modem/src'
    subprocess.run(['g++', '-O2', '-ffp-contract=off', '-std=c++17', '-static', '-pthread',
                    '-I'+str(out), '-I'+str(observer), '-I'+str(source), '-I'+str(tree), '-I'+str(HERE),
                    out/'main.cpp', '-o', out/'pair'], check=True, timeout=70)
    (out/'pin').write_text(pin(out, FILES))


def roster():
    for n in SEEDS:
        for m in PRIMARY:
            yield n, m
        if n == SEEDS[0]:
            for m in ('clean', 'other', 'cut', 'null', 'nullcw'):
                yield n, m


def assess(n, m, old, sha, lines, records):
    _, z, mode, h, prev, t = json.loads((old/'row.json').read_text())
    check((z, mode, h) == (n, m, sha) and h == digest(old/'wave'), 'audio drift')
    if n != SEEDS[0]:
        check(prev[1] == prev[2], 'previous trial')
        prev = prev[:2]+prev[3:]
    x = cw08.c.parse(lines[1])
    test = [alternative(s) for s in lines[2:4]]
    a, b = [v[2] for v in test]
    extra = not x.eom and any(v[1] for v in test)
    original = lines[:2]+lines[4:6]+[s for s in lines[6:] if not extra or s.startswith('0 ')]
    check(prev[1:] == original[1:] and t[:-1] == records[:-1] and
          prev[0].split()[0] == lines[0].split()[0], 'stock drift')
    counts, _ = cw19.inspect(n, m, original, records)
    active = any(y.attempt for y in (a, b))
    check(not extra or (m == 'combined' and not x.eom and
                         [v[1] for v in test] == [40, 20] and int(records[-2].split()[1]).bit_count() >= 2),
          'word scope')
    check(not active or extra, 'control')
    if m == 'combined':
        truth = bytes.fromhex(lines[0].split()[0])
        check(not x.eom and len(x.got) == 10 and truth.startswith(x.got), 'selected miss')
        stages = trace(lines[6:], truth, (x, a, b))
        print('views', [(v[0], v[1], v[2].end) for v in test],
              [v for v in stages if v[0] and v[1] == 2], flush=True)
        for idx, y in enumerate((a, b)):
            if y.eom:
                check(y.raw == x.raw and cw08.c.classify(y, truth) == 'E', 'wrong observation')
                counts['exact_'+str(256 << idx)] = 1
        counts['both_exact'] = int(cw08.cw07.compatible(x, a, b))
    return counts


def collect(out, build, cw19_dir, cw20_dir, verify):
    key = pin(build, FILES)
    check((build/'pin').read_text() == key, 'observer changed')
    if not verify:
        out.mkdir(mode=0o700, exist_ok=True)
    seen, messages = set(), {}
    totals = Counter()
    for n, m in roster():
        folder = out/f'{n}-{m}'
        if not verify and not folder.exists():
            with TemporaryDirectory(dir=out) as tmp:
                stage = Path(tmp)/'row'
                stage.mkdir()
                wave = stage/'wave'
                proc = subprocess.run([build/'pair', str(n), m, '01', wave], text=True,
                                      capture_output=True, timeout=20, check=True)
                row = [key, n, m, digest(wave), proc.stdout.splitlines(), proc.stderr.splitlines()]
                (stage/'row.json').write_text(json.dumps(row))
                os.rename(stage, folder)
        k, seed, exposure, sha, lines, records = json.loads((folder/'row.json').read_text())
        check((k, seed, exposure) == (key, n, m) and sha not in seen
              and digest(folder/'wave') == sha, 'identity')
        seen.add(sha)
        msg = lines[0].split()[0]
        check(messages.setdefault(n, msg) == msg and len(set(messages.values())) == len(messages),
              'payload pairing')
        print(n, m, end=' ', flush=True)
        old = (cw19_dir if n == SEEDS[0] else cw20_dir)/folder.name
        counts = assess(n, m, old, sha, lines, records)
        peak = max(totals['rss'], counts.pop('rss'))
        counts.pop('base_rss')
        totals.update(counts)
        totals['rss'] = peak
    print(dict(totals), flush=True)
    check(totals['records'] == 17 and totals['primary_EE'] == 9 and
          totals['primary_MM'] == 3, 'coverage')
    check(2*(totals['scan_ns']+totals['extra_ns']) <= totals['base_ns'] and totals['rss'] <= 65536, 'cost')
    return totals['both_exact'] == 3


if __name__ == '__main__':
    dest = Path(sys.argv[1]).resolve()
    check(not dest.is_relative_to(ROOT), 'external data only')
    if len(sys.argv) == 6 and sys.argv[5] == 'build':
        build(dest, *(Path(v).resolve() for v in sys.argv[2:5]))
    else:
        check(len(sys.argv) >= 5 and sys.argv[5:] in ([], ['--verify']), 'arguments')
        if not collect(dest, *(Path(v).resolve() for v in sys.argv[2:5]), bool(sys.argv[5:])):
            sys.exit(3)
