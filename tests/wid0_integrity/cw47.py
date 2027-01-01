# SPDX-License-Identifier: GPL-3.0-or-later
"""CW47. Check the unchanged CW36 guard on raw 50 and genuine LONG controls."""
from array import array
from collections import Counter
import json
import math
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

from cw01_stock import check, ROOT, HERE, PINS
from cw02 import digest, pin, replace
import cw36
import cw44

FILES = cw44.FILES + ('cw47.py',)
SELECTED = '40cc5f60beb5f4b066a7d2f7ab1d93e9736d30751d0336356778008b38997527'
SEEDS = (26138804, 26138904)


def build(out):
    check(not out.is_relative_to(ROOT), 'outside Git only')
    path = 'third_party/m110-modem/src/m110d'
    def git(*args):
        return subprocess.check_output(['git', '-C', ROOT, *args], text=True).strip()
    check(git('rev-parse', 'HEAD:'+path) == PINS[path] and
          not git('status', '--porcelain', '--', path), 'source drift')
    out.mkdir(mode=0o700)
    (out/'m110d').mkdir()
    tree = ROOT/path
    (out/'m110d/appd_rx.h').write_text(cw36.instrument((tree/'appd_rx.h').read_text()))
    src = replace((HERE/'cw35.cpp').read_text(), 'seed < 26133504 || seed > 26133804',
                  'seed < 26138804 || seed > 26138904')
    src = replace(src, '    c.wid = wid;', '    c.wid = wid;\n    c.interleaver = wid ? 1 : 3;')
    src = replace(src, '    if (argc != 6) return 2;', '''
    if (argc == 2 && std::string(argv[1]) == "saved") {
        Samples x(31232);
        if (std::fread(x.data(), sizeof(double), x.size(), stdin) != x.size()
            || std::fgetc(stdin) != EOF) return 10;
        probe(1, x);
        probe(0, x);
        return 0;
    }
    if (argc != 6) return 2;''')
    src = replace(src, '} else if ((seed/100)%2 == 0) {', '} else {')
    src = replace(src, 'const double t = 19072.+i', 'const double t = 13952.+i')
    src = replace(src, 'v[19072+i]', 'v[13952+i]')
    src = replace(src, '        for (int c : a.fields)',
                  '        std::printf("/%.17g", a.support);\n        for (int c : a.fields)')
    (out/'probe.cpp').write_text(src)
    subprocess.run(['g++', '-std=c++17', '-O2', '-ffp-contract=off', '-static', '-pthread',
                    '-I'+str(out), '-I'+str(tree.parent), out/'probe.cpp', '-o', out/'pair'],
                   check=True, timeout=65)
    (out/'pin').write_text(pin(out, FILES))


def roster():
    for j, n in enumerate(SEEDS):
        for w in (0, 1):
            for i, k in enumerate((0, 1, 2, 5, 6)):
                yield n, w, k, (j+w+i) % 2


def selected(native, trial):
    x = native.split()
    check(x[1:7] == ['single-fixed', '1', '50', '0', '1', '1'] and
          abs(float(x[8])-41353.8379771055) < 1.e-6 and x[9:13] == ['1','0','0','-1'] and x[15] == '-',
          'different selected admission')
    removed, avoided, delivered, support = cw36.assess((native, trial), '', 0, 5, False)
    check((removed, avoided, delivered) == (1, 1, 0) and support, 'not prevented')
    return support


def controls(native, trial, truth, wid, k):
    if k >= 5:
        return cw36.assess((native, trial), truth, wid, k, False)
    x, reads, valid, attempt, end = cw36.outcome(native, truth, 0)
    y, _, accepted, tried, final = cw36.outcome(trial, truth, 1)
    check(x[1:13] == y[1:13] and x[15:] == y[15:], 'changed control')
    check(valid == accepted == 1 and int(x[3]) == (83 if wid else 50)
          and int(x[4]) == wid and x[1] == ('single-fixed' if k == 0 else 'nine-fixed')
          and (k != 2 or x[5] == '1') and end == final == (k != 2), 'positive or cut')
    return 0, attempt-tried, end, [r[6] for r in reads if r[6] >= 0]


def capture(out, folder, key, item, wave):
    with TemporaryDirectory(dir=out) as tmp:
        tmp = Path(tmp)
        if item:
            cmd = [out/'pair', *map(str, item), tmp/'wave']
            data = None
        else:
            cmd = [out/'pair', 'saved']
            data = wave.read_bytes()
            (tmp/'wave').write_bytes(data)
            check(digest(tmp/'wave') == SELECTED, 'selected digest')
        proc = subprocess.run(cmd, input=data, capture_output=True, check=True, timeout=15)
        check(not proc.stderr, 'stderr')
        row = [key, item, digest(tmp/'wave'), proc.stdout.decode().splitlines()]
        (tmp/'row.json').write_text(json.dumps(row))
        # Install both files together, never overwriting an existing receipt.
        dest = tmp/'pair'
        dest.mkdir()
        for f in ('wave', 'row.json'):
            (tmp/f).rename(dest/f)
        dest.rename(folder)


def collect(out, wave, verify):
    check(not out.is_relative_to(ROOT) and not wave.is_relative_to(ROOT), 'external only')
    key = pin(out, FILES)
    check((out/'pin').read_text() == key and digest(wave) == SELECTED, 'pin or selection')
    seen, messages = set(), {}
    totals = Counter()
    for item in (None, *roster()):
        folder = out/('-'.join(map(str, item)) if item else 'selected')
        if not verify and not folder.exists():
            capture(out, folder, key, item, wave)
        stamp, identity, h, lines = json.loads((folder/'row.json').read_text())
        check(stamp == key and identity == (list(item) if item else None)
              and h not in seen and h == digest(folder/'wave'), 'receipt')
        seen.add(h)
        a = array('d', (folder/'wave').read_bytes())
        check(len(a) and all(map(math.isfinite, a)), 'samples')
        if not item:
            trial, native = lines
            check(h == SELECTED and len(a) == 31232, 'selected wave')
            print('selected', native.split()[1:13], native.split()[16:],
                  trial.split()[1:13], trial.split()[16:], flush=True)
            q = selected(native, trial)
            cpu, alt = int(native.split()[13]), int(trial.split()[13])
            print('selected support', q, cpu, alt, max(int(t.split()[14]) for t in lines), flush=True)
            check(2*alt <= 3*cpu, 'selected cost')
            continue
        n, w, k, first = item
        if k == 0:
            signals = {}
        signals[k] = a
        header, *arms = lines
        *fields, truth = header.split()
        check(fields == list(map(str, (n, w, k, len(a)))) and len(bytes.fromhex(truth)) == 15
              and messages.setdefault(n, truth) == truth, 'identity')
        native, trial = arms[::1-2*first]
        print(n, w, k, end=' ', flush=True)
        changed, avoided, exact, q = controls(native, trial, truth, w, k)
        if k == 6:
            cw44.twins(signals)
        print(changed, avoided, exact, q, flush=True)
        totals.update(rows=1, removed=changed, avoided=avoided, exact=exact,
                      cuts=int(k == 2), noise=int(k >= 5),
                      stock_ns=int(native.split()[13]), trial_ns=int(trial.split()[13]))
        totals['rss'] = max(totals['rss'], int(native.split()[14]), int(trial.split()[14]))
    print(dict(totals), flush=True)
    check(len(seen) == 21 and len(set(messages.values())) == 2
          and (totals['exact'], totals['cuts'], totals['noise']) == (8, 4, 8)
          and 2*totals['trial_ns'] <= 3*totals['stock_ns'], 'coverage or cost')
    return cw36.advance(totals, 1) and totals['avoided'] > 0


if __name__ == '__main__':
    folder = Path(sys.argv[2]).resolve()
    if sys.argv[1] == 'build':
        check(len(sys.argv) == 3, 'build args')
        build(folder)
    else:
        check(len(sys.argv) == 4 and sys.argv[1] in ('run', 'verify'), 'usage')
        if not collect(folder, Path(sys.argv[3]).resolve(), sys.argv[1] == 'verify'):
            sys.exit(3)
