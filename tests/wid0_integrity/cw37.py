# SPDX-License-Identifier: GPL-3.0-or-later
"""CW37. Move the extra chirp duration before the weak word, leaving the marker untouched."""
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
import cw28
import cw30
import cw33

FILES = cw33.FILES + ('cw37.py',)
SEEDS = (26134304, 26134404)


def build(out, base, driver, observer, source):
    check(not out.exists() and not out.is_relative_to(ROOT), 'external build')
    for directory, files, hashes in [
            (source, cw28.cw08.FILES, cw28.cw15.OBSERVER),
            (observer, cw28.cw18.FILES, cw28.cw19.SHADOW),
            (driver, cw28.FILES, {
                'm110d/appd_rx.h': '5bce7a6a3ad221080b246e13aaa5054b19cf2c233b6e3d0fd3c5cb055b14ab96'}),
            (base, cw33.FILES, {
                'main.cpp': '254c58f307ae9a07dee8345daedb5358da98666f9afd9f5deaf0fcb8a91c98cf'})]:
        check(not directory.is_relative_to(ROOT) and (directory/'pin').read_text() == pin(directory, files),
              'source or build drift')
        for name, sha in hashes.items():
            check(digest(directory/name) == sha, name)
    for path, sha in PINS.items():
        def git(*args):
            return subprocess.check_output(['git', '-C', ROOT, *args], text=True).strip()
        check(git('rev-parse', 'HEAD:'+path) == sha and not git('status', '--porcelain', '--', path), path)
    out.mkdir(mode=0o700)
    main = (base/'main.cpp').read_text()
    main = replace(main, 'const double t = 19072.+i;', 'const double t = 24192.-span+i;')
    main = replace(main, 'audio[19072+i] += x;', 'audio[24192-span+i] += x;')
    (out/'main.cpp').write_text(main)
    tree = ROOT/'third_party/m110-modem/src'
    subprocess.run(['g++', '-O2', '-ffp-contract=off', '-std=c++17', '-static', '-pthread',
                    '-I'+str(driver), '-I'+str(observer), '-I'+str(source), '-I'+str(tree), '-I'+str(HERE),
                    out/'main.cpp', '-o', out/'pair'], check=True, timeout=65)
    (out/'pin').write_text(pin(out, FILES))


def verify_inputs(waves):
    short = {m: waves[m] for m in ('dual', 'dip', 'null')}
    short.update({m: waves[key] for key, m in cw30.SHORT.items()})
    cw28.cw19.verify_inputs(short)
    check(all(len(v) == 31232 and all(map(math.isfinite, v)) for v in waves.values()), 'samples')
    for brief, full in cw30.SHORT.items():
        a, b = waves[brief], waves[full]
        check(a[:13952] == b[:13952] and a[19168:] == b[19168:] and a != b,
              'changed marker, prefix or shared sweep')
    a, b, c, d, z, t = (waves[m] for m in (*cw30.PRIMARY, 'null', 'nullcw'))
    for i in range(13952, 24192):
        pulse = t[i]-z[i]
        check(abs(c[i]-a[i]-pulse) < 1.e-12 and abs(d[i]-b[i]-pulse) < 1.e-12, 'interference')
    check(sum((t[i]-z[i])**2 for i in range(13952, 19072)) > 0, 'no leading exposure')


def contrast(rows):
    # Status, accepted prefix, rejected word index, stable, global, aligned.
    a, b = rows['combined'], rows['briefdip']
    return (a[0] == 'ME' and b[0] == 'MM' and a[1:4] == b[1:4] and a[2:4] == (2, True)
            and a[4] and not b[4] and min(a[5], b[5]) >= 8
            and all(rows[m][0] == 'EE' for m in (*cw30.PRIMARY[:-1], 'brief')))


def run(out, build, verify):
    check(not out.is_relative_to(ROOT) and not build.is_relative_to(ROOT), 'external only')
    key = pin(build, FILES)
    check((build/'pin').read_text() == key, 'build')
    if not verify:
        out.mkdir(mode=0o700, exist_ok=True)
    seen, messages, outcomes, totals = set(), set(), {}, Counter()
    for n in SEEDS:
        signals, rows = {}, {}
        outcomes[n] = {}
        for m in cw30.MODES:
            folder = out/f'{n}-{m}'
            if not verify and not folder.exists():
                with TemporaryDirectory(dir=out) as tmp:
                    stage = Path(tmp)/'row'
                    stage.mkdir()
                    wave = stage/'wave'
                    proc = subprocess.run([build/'pair', str(n), cw30.SHORT.get(m, m),
                                           '01' if m in cw30.SHORT else '10', wave], text=True,
                                          capture_output=True, timeout=18, check=True)
                    row = [key, n, m, digest(wave), proc.stdout.splitlines(), proc.stderr.splitlines()]
                    (stage/'row.json').write_text(json.dumps(row))
                    os.rename(stage, folder)
            k, seed, mode, sha, lines, records = json.loads((folder/'row.json').read_text())
            check((k, seed, mode) == (key, n, m) and digest(folder/'wave') == sha and sha not in seen,
                  'identity')
            seen.add(sha)
            truth = bytes.fromhex(lines[0].split()[0])
            if m == cw30.MODES[0]:
                check(truth not in messages and len(truth) == 15, 'message')
                messages.add(truth)
                paired = truth
            check(truth == paired, 'pairing')
            if m in (*cw30.PRIMARY, *cw30.SHORT, 'null', 'nullcw'):
                signals[m] = array('d', (folder/'wave').read_bytes())
            print(n, m, end=' ', flush=True)
            t = cw33.score(n, m, lines, records, sha, False)
            outcomes[n][m] = t
            totals['rss'] = max(totals['rss'], t['rss'])
            for name in ('records', 'base_ns', 'scan_ns', 'extra_ns', 'filtered'):
                totals[name] += t[name]
            if m in (*cw30.PRIMARY, 'brief', 'briefdip'):
                base, trial = [cw28.cw08.c.parse(s) for s in lines[1:3]]
                status = ''.join(cw28.cw08.c.classify(x, truth) for x in (base, trial))
                _, length, both, _, _ = cw28.cw18.evidence(records)
                rows[m] = status, base.got, base.blocks, bool(t['permitted']), both, length
                check('W' not in status, 'wrong delivered')
                if m in ('combined', 'briefdip') and status in ('MM', 'ME'):
                    check(base.got == truth[:10] and base.blocks == 2, 'incorrect carried prefix')
        verify_inputs(signals)
        totals['contrasts'] += int(contrast(rows))
    totals.update(cw30.summarize(outcomes))
    print(dict(totals), flush=True)
    return cw30.passed(totals) and totals['contrasts'] > 0


if __name__ == '__main__':
    if sys.argv[1] == 'build':
        build(*(Path(p).resolve() for p in sys.argv[2:]))
    else:
        check(len(sys.argv) == 4 and sys.argv[1] in ('run', 'verify'), 'arguments')
        if not run(Path(sys.argv[2]).resolve(), Path(sys.argv[3]).resolve(), sys.argv[1] == 'verify'):
            sys.exit(3)
