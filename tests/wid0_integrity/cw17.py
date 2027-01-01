# SPDX-License-Identifier: GPL-3.0-or-later
"""Trace aligned spectral evidence on saved CW14 controls without changing a gate."""
from collections import Counter
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

from cw01_stock import ROOT, HERE, PINS, check
from cw02 import digest, pin, replace
import cw14
from cw15 import OBSERVER

FILES = cw14.c.FILES + ('cw14.py', 'cw15.py', 'cw17.py')


def build(out, source):
    check(not out.exists() and not source.is_relative_to(ROOT), 'external build')
    check((source/'pin').read_text() == pin(source, cw14.c.FILES), 'observer')
    for name, sha in OBSERVER.items():
        check(digest(source/name) == sha, name)
    for path, sha in PINS.items():
        def git(*args):
            return subprocess.check_output(['git', '-C', ROOT, *args], text=True).strip()
        check(git('rev-parse', 'HEAD:'+path) == sha and not git('status', '--porcelain', '--', path), path)
    out.mkdir(mode=0o700)
    (out/'m110d').mkdir()
    hook = '            if (b+hop < int(y.size())) {'
    h = (source/'m110d/appd_rx.h').read_text()
    (out/'m110d/appd_rx.h').write_text(replace(h, hook, hook+
        '\n                std::fprintf(stderr, "%d %d %d %d\\n", n, b+hop-start, center, int(hit));'))
    (out/'main.cpp').write_text((source/'main.cpp').read_text())
    tree = ROOT/'third_party/m110-modem/src'
    subprocess.run(['g++', '-O2', '-ffp-contract=off', '-std=c++17', '-static', '-pthread',
                    '-I'+str(out), '-I'+str(source), '-I'+str(tree), '-I'+str(HERE),
                    out/'main.cpp', '-o', out/'pair'], check=True, timeout=70)
    (out/'pin').write_text(pin(out, FILES))


def longest(traces, activity):
    bins = {256: {}, 512: {}}
    for line in traces:
        n, t, center, hit = map(int, line.split())
        check(n in bins and t == len(bins[n])*n//2 and abs(center) <= n//8
              and hit in (0, 1), 'trace')
        bins[n][t] = center, hit
    for n, (hits, windows, _) in zip(bins, activity, strict=True):
        check(len(bins[n]) == windows and sum(h for _, h in bins[n].values()) == hits,
              'window count')
    best = current = 0
    previous = None
    for t, (wide, h) in bins[512].items():
        narrow, k = bins[256][t]
        if h and k and abs(wide-2*narrow) <= 2:
            current = current+1 if previous is not None and abs(wide-previous) <= 1 else 1
            previous = wide
            best = max(best, current)
        else:
            current, previous = 0, None
    return best


def run(out, build_dir, old, verify):
    key = pin(build_dir, FILES)
    check((build_dir/'pin').read_text() == key, 'pin')
    if not verify:
        out.mkdir(mode=0o700, exist_ok=True)
    totals = Counter()
    seen = set()
    for n, m in cw14.roster(0):
        if m not in cw14.PRIMARY:
            continue
        folder = out/f'{n}-{m}'
        original = old/folder.name
        k, z, mode, h, prev = json.loads((original/'row.json').read_text())
        check((n, m) == (z, mode) and digest(original/'wave') == h and h not in seen and
              k.split()[1:] == [digest(HERE/f) for f in cw14.c.FILES+('cw14.py',)], 'input')
        seen.add(h)
        if not verify and not folder.exists():
            with TemporaryDirectory(dir=out) as tmp:
                stage = Path(tmp)/'row'
                stage.mkdir()
                wave = stage/'wave'
                proc = subprocess.run([build_dir/'pair', str(n), m, '01', wave], text=True,
                                      capture_output=True, timeout=20, check=True)
                row = [key, n, m, digest(wave), proc.stdout.splitlines(), proc.stderr.splitlines()]
                (stage/'row.json').write_text(json.dumps(row))
                os.rename(stage, folder)
        ref, seed, exposure, sha, lines, traces = json.loads((folder/'row.json').read_text())
        check((ref, seed, exposure, sha) == (key, n, m, h) and digest(folder/'wave') == h, 'identity')
        def signature(r):
            msg, *meta = r[0].split()
            return msg, meta[-2:], r[1:]
        check(signature(prev) == signature(lines), 'observer drift')
        counts, pair, activity, _ = cw14.score(n, m, lines)
        check(pair == 'EE' and not counts['proposed'], 'exact bypass')
        length = longest(traces, activity)
        found = length >= 8
        positive = m in ('late', 'full')
        print(n, m, activity, length, found, flush=True)
        totals['positive' if positive else 'false'] += int(found)
        totals['stock_ns'] += counts['base_ns']
        totals['extra_ns'] += counts['extra_ns']
        totals['rss'] = max(totals['rss'], counts['rss'])
    check(len(seen) == 8, 'coverage')
    print(dict(totals))
    return totals['positive'] == 4 and not totals['false']


if __name__ == '__main__':
    dest = Path(sys.argv[1]).resolve()
    check(not dest.is_relative_to(ROOT), 'external data only')
    src = Path(sys.argv[2]).resolve()
    if sys.argv[3:] == ['build']:
        build(dest, src)
    else:
        check(len(sys.argv) >= 4 and sys.argv[4:] in ([], ['--verify']), 'arguments')
        if not run(dest, src, Path(sys.argv[3]).resolve(), bool(sys.argv[4:])):
            sys.exit(3)
