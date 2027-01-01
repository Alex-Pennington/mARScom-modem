# SPDX-License-Identifier: GPL-3.0-or-later
"""CW42. One dB depth difference, identical additive interference, unchanged CW40."""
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
import cw18
import cw39
import cw40
from cw41 import SOURCE, HEADER

FILES = cw40.FILES + ('cw41.py', 'cw42.py')
GROUPS = ((26137404, 26137504), (26137604, 26137704))
MILD = {'dip7': 'dip', 'both7': 'combined'}
MODES = ('clean', 'other', 'cut', 'null', 'nullcw', 'dual', 'third', 'dip7', 'dip', 'both7', 'combined')
SIGNALS = MODES[5:]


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
    # A '-' selects a 7 dB signal dip instead of 8 dB, never a decoder option.
    main = (base/'main.cpp').read_text()
    main = replace(main, 'if (argc != 5 || (order != "01" && order != "10")) return 2;',
                   'if (argc != 5 || order == "01") return 2;')
    main = replace(main, 'std::pow(10., -.4)', 'std::pow(10., order == "-" ? -.35 : -.4)')
    main = replace(main, 'order == "10" ? 10240 : 5120', '10240')
    out.mkdir(mode=0o700)
    (out/'main.cpp').write_text(main)
    tree = ROOT/'third_party/m110-modem/src'
    subprocess.run(['g++', '-O2', '-ffp-contract=off', '-std=c++17', '-static', '-pthread',
                    '-I'+str(base), '-I'+str(observer), '-I'+str(source), '-I'+str(tree), '-I'+str(HERE),
                    out/'main.cpp', '-o', out/'pair'], check=True, timeout=70)
    (out/'pin').write_text(pin(out, FILES))


def verify_samples(w):
    check(all(len(x) == 31232 and all(map(math.isfinite, x)) for x in w.values()), 'shape')
    a, z, t = (w[k] for k in ('dual', 'null', 'nullcw'))
    check(z[:13952] == t[:13952] and z[24192:] == t[24192:], 'noise scope')
    check(z[13952:19072] != t[13952:19072] and z[19072:24192] != t[19072:24192], 'sweep absent')
    for k, j, db in [('dual', 'third', 0), ('dip7', 'both7', 7), ('dip', 'combined', 8)]:
        b, c = w[k], w[j]
        check(a[:19072] == b[:19072] and a[24192:] == b[24192:] == c[24192:]
              and a[:13952] == c[:13952], 'changed prefix or marker')
        for i in range(13952, 24192):
            edge = max(0., min(1., (i-19072)/96., (24191-i)/96.))
            expected = (10**(-db/20)-1)*edge*(a[i]-z[i])
            check(abs(b[i]-a[i]-expected) < 1.e-12 and
                  abs(c[i]-b[i]-(t[i]-z[i])) < 1.e-12, 'changed dip or interference')
    check(w['both7'] != w['combined'] and w['both7'][:19072] == w['combined'][:19072], 'depth')


def contrast(rows):
    check(set(rows) == set(SIGNALS), 'coverage')
    return (all(rows[m] == 'EE' for m in SIGNALS[:4]) and
            (rows['both7'], rows['combined']) == ('WM', 'ME'))


def capture(folder, build, key, n, m):
    args = (MILD[m], '-') if m in MILD else cw39.args(m)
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
                pair, t = cw40.score(n, MILD.get(m, m), h, lines, records, False)
                if m in SIGNALS:
                    rows[m] = pair
                    totals[pair] += 1
                    x = cw40.cw29.cw08.c.parse(lines[1])
                    if pair == 'WM':
                        check(x.got[:10] == messages[n][:10] and len(x.got) == 15 and
                              x.end == 120 and 'local 2' in lines, 'wrong outside third word')
                    if pair == 'ME':
                        check(x.blocks == 2 and x.got == messages[n][:10], 'recovered prefix')
                if m not in ('clean', 'other', 'cut'):
                    waves[m] = array('d', (folder/'wave').read_bytes())
                totals['rss'] = max(totals['rss'], t['rss'])
                for k in ('records', 'base_ns', 'extra_ns', 'scan_ns', 'prevented'):
                    totals[k] += t[k]
            verify_samples(waves)
            totals['matched'] += int(contrast(rows))
        print(g, dict(totals), flush=True)
        check(totals['records'] == 22 and sum(totals[k] for k in ('EE','WM','ME','MM')) == 12
              and totals['prevented'] == totals['WM'] and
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
