# SPDX-License-Identifier: GPL-3.0-or-later
"""CW43. Change only the start of interference. Leave the CW40 receiver intact."""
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
import cw18
import cw37
import cw39
import cw40

import cw41

FILES = cw41.FILES + ('cw43.py',)
SEEDS = (26137804, 26137904)
MID = {'middle': 'third', 'middip': 'combined', 'midnoise': 'nullcw'}
SIGNALS = ('dual', 'dip', 'third', 'combined', 'middle', 'middip', 'brief', 'briefdip')
MODES = (*SIGNALS, 'clean', 'other', 'cut', 'null', 'nullcw', 'midnoise', 'briefnoise')
TWINS = ('dual', 'dip', 'third', 'middle', 'brief')


def build(out, base, observer, source):
    check(not out.exists() and not out.is_relative_to(ROOT), 'external build')
    for folder, files, hashes in [
            (source, cw40.cw29.cw08.FILES, cw40.cw29.cw23.cw15.OBSERVER),
            (observer, cw18.FILES, cw40.cw29.cw19.SHADOW),
            (base, cw40.FILES, {'main.cpp': cw41.SOURCE, 'm110d/appd_rx.h': cw41.HEADER})]:
        check(not folder.is_relative_to(ROOT) and (folder/'pin').read_text() == pin(folder, files), 'pin')
        for name, sha in hashes.items():
            check(digest(folder/name) == sha, name)
    for path, sha in PINS.items():
        def git(*args):
            return subprocess.check_output(['git', '-C', ROOT, *args], text=True).strip()
        check(git('rev-parse', 'HEAD:'+path) == sha and not git('status', '--porcelain', '--', path), path)
    # '-' selects the intermediate span. Phase always uses absolute sample time.
    main = (base/'main.cpp').read_text()
    main = replace(main, 'if (argc != 5 || (order != "01" && order != "10")) return 2;',
                   'if (argc != 5) return 2;')
    main = replace(main, 'order == "10" ? 10240 : 5120',
                   'order == "10" ? 10240 : order == "-" ? 7680 : 5120')
    out.mkdir(mode=0o700)
    (out/'main.cpp').write_text(main)
    tree = ROOT/'third_party/m110-modem/src'
    subprocess.run(['g++', '-O2', '-ffp-contract=off', '-std=c++17', '-static', '-pthread',
                    '-I'+str(base), '-I'+str(observer), '-I'+str(source), '-I'+str(tree), '-I'+str(HERE),
                    out/'main.cpp', '-o', out/'pair'], check=True, timeout=70)
    (out/'pin').write_text(pin(out, FILES))


def verify_samples(w):
    check(set(w) == set(MODES) - {'clean', 'other', 'cut'}, 'sample roster')
    cw37.verify_inputs(w)
    # The long sweep is flat at the middle onset and throughout its leading ramp.
    for base, mid, full, short in (
            ('null', 'midnoise', 'nullcw', 'briefnoise'),
            ('dual', 'middle', 'third', 'brief'),
            ('dip', 'middip', 'combined', 'briefdip')):
        a, b, c, d = (w[k] for k in (base, mid, full, short))
        check(b[:16512] == a[:16512] and c[16608:] == b[16608:] and
              b[19168:] == d[19168:] and a[24192:] == b[24192:]
              and a[16512:19072] != b[16512:19072], 'onset, suffix or marker')
        for i in range(16512, 24192):
            want = min(1., (i-16512)/96.)*(w['nullcw'][i]-w['null'][i])
            check(abs(b[i]-a[i]-want) < 1.e-12, 'intermediate exposure')


@dataclass(frozen=True)
class Result:
    pair: str
    stable: bool
    active: bool
    aligned: int
    changed: tuple
    supported_views: bool


def inspect(pair, truth, lines, records):
    _, aligned, active, _, _ = cw18.evidence(records)
    x = cw40.cw29.cw08.c.parse(lines[1])
    stable = lines[3] == 'prefix 1'
    changed = ()
    views = False
    if pair in ('MM', 'ME') and x.blocks == 2 and x.got == truth[:10] and x.raw == 17:
        # Count disagreement against the accepted bytes for each prior word.
        words = [v.split() for v in lines[8:] if v.startswith('0 ')]
        check(len(words) == 3, 'native words')
        changed = tuple(max((int(v) ^ int.from_bytes(x.got[i*5:i*5+5], 'big')).bit_count()
                            for v in word[-3:]) for i, word in enumerate(words[:2]))
        check(stable == (not any(changed)), 'stability')
        views = cw41.evidence(pair, truth, lines, records).signature is not None
    return Result(pair, stable, active, aligned, changed, views)


def contrast(rows):
    check(set(rows) == set(SIGNALS), 'missing signal')
    a, b, c = (rows[m] for m in ('combined', 'middip', 'briefdip'))
    return (a.pair == 'MM' and not a.stable and a.active and len(a.changed) == 2
            and a.changed[0] == 0 and a.changed[1] > 0
            and b.pair == 'ME' and b.active and c.pair == 'MM' and not c.active
            and min(a.aligned, b.aligned, c.aligned) >= 8
            and all(y.stable and y.changed == (0, 0) and y.supported_views for y in (b, c))
            and all(rows[m].pair == 'EE' for m in TWINS))


def capture(folder, build, key, n, m):
    args = (MID[m], '-') if m in MID else cw39.args(m)
    with TemporaryDirectory(dir=folder.parent) as tmp:
        stage = Path(tmp)/'row'
        stage.mkdir()
        wave = stage/'wave'
        p = subprocess.run([build/'pair', str(n), *args, wave], check=True,
                           text=True, capture_output=True, timeout=20)
        row = [key, n, m, digest(wave), p.stdout.splitlines(), p.stderr.splitlines()]
        (stage/'row.json').write_text(json.dumps(row))
        os.rename(stage, folder)


def collect(out, build, verify):
    check(not out.is_relative_to(ROOT) and not build.is_relative_to(ROOT), 'external only')
    key = pin(build, FILES)
    check((build/'pin').read_text() == key, 'build')
    if not verify:
        out.mkdir(mode=0o700, exist_ok=True)
    expected = {f'{n}-{m}' for n in SEEDS for m in MODES}
    check({p.name for p in out.iterdir()} <= expected, 'unexpected receipt')
    seen, messages, totals = set(), {}, Counter()
    for n in SEEDS:
        rows, waves = {}, {}
        for m in MODES:
            folder = out/f'{n}-{m}'
            if not verify and not folder.exists():
                capture(folder, build, key, n, m)
            h, lines, records = cw39.receipt(folder, key, n, m, seen, messages)
            print(n, m, end=' ', flush=True)
            pair, t = cw40.score(n, MID.get(m, m), h, lines, records, False)
            if m in SIGNALS:
                rows[m] = inspect(pair, messages[n], lines, records)
                print(n, m, rows[m], flush=True)
                totals[pair] += 1
            if m not in ('clean', 'other', 'cut'):
                waves[m] = array('d', (folder/'wave').read_bytes())
            totals['rss'] = max(totals['rss'], t['rss'])
            for k in ('records', 'base_ns', 'extra_ns', 'scan_ns', 'prevented'):
                totals[k] += t[k]
        verify_samples(waves)
        totals['matched'] += int(contrast(rows))
    print(dict(totals), flush=True)
    check(len(seen) == totals['records'] == 30 and
          sum(totals[k] for k in ('EE', 'ME', 'WM', 'MM')) == 16 and
          totals['WM'] == totals['prevented'] and
          0 <= 2*(totals['scan_ns']+totals['extra_ns']) <= totals['base_ns']
          and 0 < totals['rss'] <= 65536, 'coverage or cost')
    return totals['matched'] > 0


if __name__ == '__main__':
    if sys.argv[1] == 'build':
        check(len(sys.argv) == 6, 'build args')
        build(*(Path(p).resolve() for p in sys.argv[2:]))
    else:
        check(len(sys.argv) == 4 and sys.argv[1] in ('run', 'verify'), 'usage')
        if not collect(Path(sys.argv[2]).resolve(), Path(sys.argv[3]).resolve(),
                       sys.argv[1] == 'verify'):
            sys.exit(3)
