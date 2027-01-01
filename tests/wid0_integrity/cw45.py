# SPDX-License-Identifier: GPL-3.0-or-later
"""CW45: compare markers at bits 112 and 120 under paired third-word interference."""
from array import array
from collections import Counter
import json
import math
from pathlib import Path
import subprocess
import sys

from cw01_stock import ROOT, HERE, PINS, check
from cw02 import digest, pin, replace
import cw18
import cw39
import cw40
import cw41

FILES = cw41.FILES + ('cw45.py',)
SEEDS = (26138204, 26138304)
SIGNALS = ('dual', 'dip', 'third', 'combined')
MODES = (*SIGNALS, 'clean', 'other', 'cut', 'null', 'nullcw')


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
    # Pair two lengths on one draw. Only fixture truth generation uses the low bit.
    main = (base/'main.cpp').read_text()
    main = replace(main, 'const int seed = std::stoi(argv[1]);',
                   'const int seed = std::stoi(argv[1]) & ~1;')
    main = replace(main, '15-(seed&1)', '15-(std::stoi(argv[1])&1)')
    out.mkdir(mode=0o700)
    (out/'main.cpp').write_text(main)
    tree = ROOT/'third_party/m110-modem/src'
    subprocess.run(['g++', '-O2', '-ffp-contract=off', '-std=c++17', '-static', '-pthread',
                    '-I'+str(base), '-I'+str(observer), '-I'+str(source), '-I'+str(tree), '-I'+str(HERE),
                    out/'main.cpp', '-o', out/'pair'], check=True, timeout=70)
    (out/'pin').write_text(pin(out, FILES))


def verify_samples(w):
    check(set(w) == set(SIGNALS) | {'null', 'nullcw'}, 'signal roster')
    check(all(len(v) == 31232 and all(map(math.isfinite, v)) for v in w.values()), 'samples')
    a, b, c, d, z, t = (w[m] for m in (*SIGNALS, 'null', 'nullcw'))
    check(a[:19072] == b[:19072] and z[:13952] == t[:13952] and
          a[:13952] == c[:13952] == d[:13952] and
          a[24192:] == b[24192:] == c[24192:] == d[24192:] and z[24192:] == t[24192:],
          'stress scope')
    check(t[13952:19072] != z[13952:19072] and t[19072:24192] != z[19072:24192]
          and a != b, 'missing stress')
    for i in range(13952, 24192):
        pulse = t[i]-z[i]
        edge = max(0., min(1., (i-19072)/96., (24191-i)/96.))
        check(abs(c[i]-a[i]-pulse) < 1.e-12 and abs(d[i]-b[i]-pulse) < 1.e-12 and
              abs(b[i]-a[i]-(10**(-.4)-1)*edge*(a[i]-z[i])) < 1.e-12, 'waveform')


def common(a, b, message, prefix):
    check(len(message) == 15 and len(prefix) == 14 and message[:-1] == prefix, 'prefix')
    # Relative power is recomputed per burst, so compare normalized noise draws.
    check(len(a) == len(b) > 0, 'noise length')
    j = max(range(len(a)), key=lambda i: abs(a[i]))
    check(abs(a[j]) > 0, 'zero noise')
    gain = b[j]/a[j]
    check(gain > 0 and all(abs(y-gain*x) < 1.e-11 for x, y in zip(a, b)), 'noise drift')
    return gain


def contrast(rows):
    check(set(rows) == {(i, m) for i in (0, 1) for m in SIGNALS}, 'paired roster')
    return (rows[0, 'combined'] in ('WM', 'ME') and rows[1, 'combined'] == 'MM'
            and all(rows[i, m] == 'EE' for i in (0, 1) for m in SIGNALS[:-1]))


def collect(out, build, verify):
    check(not out.is_relative_to(ROOT) and not build.is_relative_to(ROOT), 'external only')
    key = pin(build, FILES)
    check((build/'pin').read_text() == key, 'build')
    if not verify:
        out.mkdir(mode=0o700, exist_ok=True)
    expected = {f'{n+i}-{m}' for n in SEEDS for i in (0, 1) for m in MODES}
    check({p.name for p in out.iterdir()} <= expected, 'unexpected input')
    seen, messages, totals = set(), {}, Counter()
    for seed in SEEDS:
        rows = {}
        waves = [{}, {}]
        for m in MODES:
            for i in (0, 1):
                n = seed+i
                folder = out/f'{n}-{m}'
                if not verify and not folder.exists():
                    cw39.capture(folder, build, key, n, m)
                stamp, identity, mode, h, lines, records = json.loads((folder/'row.json').read_text())
                check((stamp, identity, mode) == (key, n, m) and digest(folder/'wave') == h
                      and h not in seen, 'receipt')
                seen.add(h)
                truth = bytes.fromhex(lines[0].split()[0])
                check(len(truth) == 15-i and messages.setdefault(n, truth) == truth, 'message')
                if i:
                    check(truth == messages[seed][:-1], 'unmatched payload')
                print(n, m, end=' ', flush=True)
                pair, t = cw40.score(n, m, h, lines, records, False)
                if m in SIGNALS:
                    rows[i, m] = pair
                    totals[str(120-8*i)+'_'+pair] += 1
                    if pair in ('WM', 'ME'):
                        x = cw40.cw29.cw08.c.parse(lines[1])
                        check(not i and x.got[:10] == truth[:10] and
                              ((pair == 'ME' and x.blocks == 2 and len(x.got) == 10)
                               or (pair == 'WM' and x.end == 120 and len(x.got) == 15)),
                              'unexpected change')
                if m in SIGNALS or m.startswith('null'):
                    waves[i][m] = array('d', (folder/'wave').read_bytes())
                totals['rss'] = max(totals['rss'], t['rss'])
                for k in ('records', 'base_ns', 'extra_ns', 'scan_ns', 'prevented'):
                    totals[k] += t[k]
        for w in waves:
            verify_samples(w)
        print('noise scale', common(waves[0]['null'], waves[1]['null'],
                                    messages[seed], messages[seed+1]), flush=True)
        totals['matched'] += int(contrast(rows))
    print(dict(totals), flush=True)
    check(totals['records'] == len(seen) == 36 and len(set(messages.values())) == 4
          and len({v[:14] for v in messages.values()}) == 2
          and totals['prevented'] == totals['120_WM']
          and 0 <= 2*(totals['extra_ns']+totals['scan_ns']) <= totals['base_ns']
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
