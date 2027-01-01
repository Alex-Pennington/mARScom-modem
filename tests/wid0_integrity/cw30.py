# SPDX-License-Identifier: GPL-3.0-or-later
"""CW30. Matched short and continuous chirps, unchanged CW28 receiver."""
from array import array
from collections import Counter
import json
import math
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

from cw01_stock import ROOT, HERE, check
from cw02 import digest, pin, replace
import cw19
import cw28
from cw19 import PRIMARY

FILES = cw28.FILES + ('cw30.py',)
GROUPS = ((26132104, 26132204), (26132304, 26132404))
SHORT = {'brief': 'third', 'briefdip': 'combined', 'briefnoise': 'nullcw'}
MODES = (*PRIMARY, 'brief', 'briefdip', 'clean', 'other', 'cut', 'null', 'nullcw', 'briefnoise')


def build(out, driver, observer, source):
    check(not out.exists() and not any(x.is_relative_to(ROOT) for x in (driver, observer, source)), 'build')
    for directory, files, hashes in [
            (source, cw28.cw08.FILES, cw28.cw15.OBSERVER),
            (observer, cw28.cw18.FILES, cw19.SHADOW),
            (driver, cw28.FILES, {
                'main.cpp': 'b5c8154b4caecea33af390f767ff03cebdcb07ef3507f8ae32d52d30b1bcfe25',
                'm110d/appd_rx.h': '5bce7a6a3ad221080b246e13aaa5054b19cf2c233b6e3d0fd3c5cb055b14ab96'})]:
        check((directory/'pin').read_text() == pin(directory, files), 'pin')
        for name, sha in hashes.items():
            check(digest(directory/name) == sha, name)
    out.mkdir(mode=0o700)
    main = (driver/'main.cpp').read_text()
    main = replace(main, 'argc != 5 || order != "01"', 'argc != 5 || (order != "01" && order != "10")')
    main = replace(main, """            for (int i = 0; i < 5120; ++i) {
                const double t = 19072.+i;""", """            const int span = order == "10" ? 10240 : 5120;
            for (int i = 0; i < span; ++i) {
                const double t = 19072.+i;""")
    main = replace(main, '(5119-i)/96.});\n                const double x = edge*amp',
                   '(span-1-i)/96.});\n                const double x = edge*amp')
    (out/'main.cpp').write_text(main)
    tree = ROOT/'third_party/m110-modem/src'
    subprocess.run(['g++', '-O2', '-ffp-contract=off', '-std=c++17', '-static', '-pthread',
                    '-I'+str(driver), '-I'+str(observer), '-I'+str(source), '-I'+str(tree), '-I'+str(HERE),
                    out/'main.cpp', '-o', out/'pair'], check=True, timeout=70)
    (out/'pin').write_text(pin(out, FILES))


def roster(group):
    check(group in range(2), 'group')
    return [(n, m) for n in GROUPS[group] for m in MODES]


def verify_inputs(waves):
    old = {m: waves[m] for m in ('dual', 'dip', 'null')}
    old.update({m: waves[key] for key, m in SHORT.items()})
    cw19.verify_inputs(old)
    a, b, c, d, z, t = (waves[m] for m in (*PRIMARY, 'null', 'nullcw'))
    check(all(len(v) == 31232 and all(map(math.isfinite, v)) for v in waves.values()), 'samples')
    for short, long in SHORT.items():
        u, v = waves[short], waves[long]
        check(u[:24096] == v[:24096] and u[29312:] == v[29312:] and u != v, 'duration')
    for i in range(19072, 29312):
        pulse = t[i]-z[i]
        check(abs(c[i]-a[i]-pulse) < 1.e-12 and abs(d[i]-b[i]-pulse) < 1.e-12, 'additive')
    check(sum((t[i]-z[i])**2 for i in range(24192, 29312)) > 0, 'missing continuation')


def summarize(outcomes):
    t = Counter()
    for o in outcomes.values():
        check(set(o) == set(MODES), 'missing exposure')
        if o['combined']['actual_ME'] and all(o[m]['actual_EE'] for m in PRIMARY[:-1]):
            t['matched_gains'] += 1
        for m in (*PRIMARY, 'brief', 'briefdip'):
            prefix = 'short_' if m in SHORT else 'primary_'
            for k in ('EE', 'WW', 'MM', 'ME'):
                t[prefix+k] += o[m]['actual_'+k]
    return t


def passed(t):
    check(t['records'] == 24 and all(sum(t[p+k] for k in ('EE', 'WW', 'MM', 'ME')) == n
          for p, n in [('primary_', 8), ('short_', 4)]), 'coverage')
    check(2*(t['scan_ns']+t['extra_ns']) <= t['base_ns'] and t['rss'] <= 65536, 'cost')
    return t['matched_gains'] > 0


def group_run(out, build, group, key, seen, messages, verify):
    totals, signals, outcomes = Counter(), {}, {}
    for n, m in roster(group):
        folder = out/f'{n}-{m}'
        if not verify and not folder.exists():
            with TemporaryDirectory(dir=out) as tmp:
                stage = Path(tmp)/'row'
                stage.mkdir()
                wave = stage/'wave'
                proc = subprocess.run([build/'pair', str(n), SHORT.get(m, m),
                                      '01' if m in SHORT else '10', wave], text=True,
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
        if m in (*PRIMARY, *SHORT, 'null', 'nullcw'):
            samples = array('d')
            samples.frombytes((folder/'wave').read_bytes())
            signals.setdefault(n, {})[m] = samples
        print(n, m, end=' ', flush=True)
        counts = cw28.assess(n, SHORT.get(m, m), lines, records)
        outcomes.setdefault(n, {})[m] = counts
        peak = max(totals['rss'], counts.pop('rss'))
        counts.pop('base_rss')
        for k in ('base_ns', 'extra_ns', 'scan_ns', 'records'):
            totals[k] += counts[k]
        totals['rss'] = peak
    for waves in signals.values():
        verify_inputs(waves)
    totals.update(summarize(outcomes))
    print(group, dict(totals), flush=True)
    return passed(totals)


def collect(out, build, group, verify):
    check(group in range(len(GROUPS)), 'scope')
    key = pin(build, FILES)
    check((build/'pin').read_text() == key, 'pin')
    if not verify:
        out.mkdir(mode=0o700, exist_ok=True)
    seen, messages = set(), {}
    for g in range(group+1):
        if not group_run(out, build, g, key, seen, messages, verify or g < group):
            print('HOLD: no matched exact gain')
            return False
    return True


if __name__ == '__main__':
    dest = Path(sys.argv[1]).resolve()
    check(not dest.is_relative_to(ROOT), 'external data only')
    if len(sys.argv) == 6 and sys.argv[5] == 'build':
        build(dest, *(Path(v).resolve() for v in sys.argv[2:5]))
    else:
        check(len(sys.argv) >= 4 and sys.argv[4:] in ([], ['--verify']), 'arguments')
        if not collect(dest, Path(sys.argv[2]).resolve(), int(sys.argv[3]), bool(sys.argv[4:])):
            sys.exit(3)
