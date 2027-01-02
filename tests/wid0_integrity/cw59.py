# SPDX-License-Identifier: GPL-3.0-or-later
"""CW59. Check a second-word observation after every CW49 decision."""
from array import array
from collections import Counter
from contextlib import redirect_stdout
import io
import json
import math
from pathlib import Path
import subprocess
import sys

from cw01_stock import ROOT, HERE, PINS, check
from cw02 import digest, pin, replace
import cw05
import cw06
import cw08
import cw18
import cw29
import cw45_audit as audit
import cw49
import cw58

FILES = cw49.FILES + ('cw58.py', 'cw59.py', 'cw59_observe.inc')
SEEDS = (26142604, 26142704)
MODES = ('clean', 'cut', 'other', 'null', 'nullcw', 'dual', 'dip', 'partial', 'third', 'combined')


def build(out, base, observer, source):
    check(not out.exists() and not out.is_relative_to(ROOT), 'external build')
    for folder, files, hashes in (
            (source, cw08.FILES, cw29.cw23.cw15.OBSERVER),
            (observer, cw18.FILES, cw29.cw19.SHADOW),
            (base, cw49.FILES, cw58.PINS)):
        check(not folder.is_relative_to(ROOT) and (folder/'pin').read_text() == pin(folder, files),
              'input pin')
        for f, h in hashes.items():
            check(digest(folder/f) == h, 'source drift')
    for f, h in PINS.items():
        def git(*args):
            return subprocess.check_output(['git', '-C', ROOT, *args], text=True).strip()
        check(git('rev-parse', 'HEAD:'+f) == h and not git('status', '--porcelain', '--', f), f)
    rx = 'm110d/appd_rx.h'
    header = (base/rx).read_text()
    start = header.index('    void cw23_views(')
    end = header.index('    mutable bool cw28_active', start)
    method = replace(header[start:end], 'cw23_views(', 'cw59_views(')
    method = replace(method, 'word < 2', 'word != 1')
    main = (base/'main.cpp').read_text()
    original = main[main.index('    const auto begin = thread_ns();'):]
    main = replace(main, 'const int j = 19072+i;', 'const int j = 13952+i;')
    main = replace(main, 'std::pow(10., -.4)', 'std::pow(10., -.2)')
    check(main.endswith(original) and main.endswith('\n}\n'), 'receiver drift')
    main = main[:-2]+'#include "cw59_observe.inc"\n}\n'
    out.mkdir(mode=0o700)
    (out/'m110d').mkdir()
    (out/rx).write_text(header[:end]+method+header[end:])
    (out/'main.cpp').write_text(main)
    tree = ROOT/'third_party/m110-modem/src'
    subprocess.run(['g++', '-O2', '-ffp-contract=off', '-std=c++17', '-static', '-pthread',
                    *['-I'+str(d) for d in (out, base, observer, source, tree, HERE)],
                    out/'main.cpp', '-o', out/'pair'], check=True, timeout=65)
    (out/'pin').write_text(pin(out, FILES))


def roster():
    for j, seed in enumerate(SEEDS):
        for k, m in enumerate(MODES):
            for i in (0, 1):
                yield seed+i, m, (j+k+i) % 2


def samples(w, m):
    """Check the attenuation against the separately rendered noise, not the mixture."""
    y = w[m]
    count = {'cut': 24192, 'partial': 26752, 'other': 23232}.get(m, 31232)
    check(len(y) == count and all(map(math.isfinite, y)), 'extent')
    if m == 'cut':
        check(y == w['clean'][:24192], 'clean cut')
    if m == 'nullcw':
        z = w['null']
        check(y[:13952] == z[:13952] and y[24192:] == z[24192:] and
              all(y[j:j+5120] != z[j:j+5120] for j in (13952, 19072)), 'sweep')
    if m not in ('dip', 'third', 'combined', 'partial'):
        return
    a, z, pulse = w['dual'], w['null'], w['nullcw']
    check(y[:13952] == a[:13952] and y[24192:] == a[24192:count], 'outside')
    if m == 'dip':
        check(y[19072:] == a[19072:] and y != a, 'dip scope')
    if m == 'combined':
        check(w['partial'] == y[:26752] and y[19072:] == w['third'][19072:], 'partner')
    for i in range(13952, 24192):
        g = min(1., (i-13952)/96., max(0., (19071-i)/96.))
        delta = (10**(-.2)-1)*g*(a[i]-z[i]) if m != 'third' else 0.
        sweep = pulse[i]-z[i] if m != 'dip' else 0.
        check(abs(y[i]-a[i]-delta-sweep) < 1e-12, 'placement')


def split(row, arm):
    lines, logs = row
    i, = [i for i, s in enumerate(lines) if s.startswith('observer ')]
    ns, peak, active, *times = map(int, lines[i].split()[1:])
    original = [lines[:i], logs]
    msg, _, raw, _, _, _, rss = cw49.unpack(original, arm)
    check(ns >= 0 and rss <= peak <= 65536 and len(times) == 6, 'cost or times')
    x = cw05.parse(raw[1])
    mask = int(logs[-2].split()[1])
    eligible = (x.acq and x.ok and x.raw == 17 and x.attempt and x.eom
                and x.end == len(x.got)*8 and len(x.got) >= 10 and mask.bit_count() >= 2)
    check(active == int(eligible), 'observer scope')
    arms = [cw06.alternative(s) for s in lines[i+1:i+3]]
    check([a[1] for a in arms] == ([40, 20] if active else [0, 0]), 'windows')
    stages = lines[i+3:]
    check(all(s.startswith(('1 ', '2 ')) for s in stages) and (active or not stages),
          'observer stages')
    return original, ns, peak, (times, arms, stages)


def flag(x, times, views, stages):
    """The predicate never sees a seed, mode or transmitted bits."""
    if not (x.acq and x.blocks > 0 and cw05.target(x) and x.raw == 17 and x.attempt and x.eom and x.end == len(x.got)*8
            and len(x.got) >= 10 and times[0] == times[1] == times[2] and times[3:] == [0]*3):
        return False
    a, b = views
    if not (a.got == b.got and len(a.got) == len(x.got) and a.got != x.got and
            a.got[:5]+a.got[10:] == x.got[:5]+x.got[10:]):
        return False
    for arm, v in enumerate(views, 1):
        if not (v.attempt and v.eom and v.raw == x.raw and v.end == x.end
                and v.blocks == x.blocks and cw05.target(v)):
            return False
        words = [s.split()[4:] for s in stages if s.startswith(str(arm)+' ')]
        full = (v.got+audit.MARKER).ljust(v.blocks*5, b'\0')
        if len(words) != v.blocks or len(full) != v.blocks*5:
            return False
        for j, word in enumerate(words):
            if list(map(int, word)) != [int.from_bytes(full[j*5:j*5+5], 'big')]*3:
                return False
    return True


def control(m, extra):
    _, arms, stages = extra
    # A clean native WID 0 end may be scanned. Counting windows does
    # not mean that either view reached the activity gate for decoding.
    check(not stages and all(not v.attempt and not v.eom and (m == 'clean' or not windows)
                             for _, windows, v in arms), 'control activation')


def first_pin(key):
    # The scoring-only correction must match every input except this driver.
    fields = key.split()
    fields[-2] = 'e4b500104ab6b9018f568113dc03fe167c8624ef909eefa16ea8ebc155720af1'
    return ' '.join(fields)


def inspect(rows, n, m, h):
    (base, _, rss0, extra), (guarded, ns, rss1, paired) = [split(row, i)
                                                           for i, row in enumerate(rows)]
    msg, _, raw, logs, native, _, _ = cw49.unpack(base, 0)
    truth, _, trial, _, _, cost, _ = cw49.unpack(guarded, 1)
    check(msg == truth and len(msg) == 15-n%2, 'truth')
    if not m.startswith('null'):
        check(extra == paired, 'observer drift')
    t = Counter(pairs=1, native_ns=native, cw49_ns=cost, observer_ns=ns,
                peak=max(rss0, rss1))
    if m in cw49.cw45.SIGNALS:
        times, arms, stages = extra
        views = [a[2] for a in arms]
        x = cw05.parse(raw[1])
        hit = flag(x, times, views, stages)
        outcomes = ''.join(audit.state(s.split(), msg)
                           for s in (raw[1], raw[2], cw49.final(raw), cw49.final(trial)))
        t[outcomes] += 1
        detail = cw58.inspect(raw, logs, msg)
        detail['flag'] = int(hit)
        t['flags'] = int(hit)
        t['observed'] = int(bool(arms[0][1]))
        t['complete'] = int(all(v.eom for v in views))
        if x.eom:
            original, j, local, passes = cw29.cw23.split(raw[:2]+raw[3:])
            native_stages = [s for s in passes if s.startswith('0 ')]
            records = cw06.trace(native_stages+stages, msg, (x, *views))
            detail['errors2'] = [(idx, q, e) for idx, k, q, _, _, e in records if k == 1]
            detail['damage'] = [sum((a^b).bit_count() for a, b in zip(x.got[i:i+5], msg[i:i+5]))
                                for i in (0, 5, 10)]
            detail['global'] = ''.join(cw05.classify(cw06.alternative(s)[2], msg)
                                       for s in original[2:4])
            detail['third_local'] = ''.join(cw05.classify(v, msg) for _, _, v in local)
            detail['word2_local'] = ''.join(cw05.classify(v, msg) for v in views)
            detail['hits'] = [a[0] for a in arms]
            t['bad_word2'] = int(x.got[5:10] != msg[5:10])
        print(n, m, outcomes, dict(detail), flush=True)
        check(not hit or (outcomes == 'WWWW' and views[0].got == msg), 'false flag')
        check(all(not v.eom or (cw05.classify(v, msg) == 'E' and v.raw == 17)
                  for v in views), 'unsafe word-two observation')
    else:
        control(m, extra)
        control(m, paired)
    # No flag ever modifies these arguments or the original stop conditions.
    with redirect_stdout(io.StringIO()):
        _, counts = cw49.score(n, m, h, [base, guarded])
    if m in cw49.cw45.SIGNALS:
        check(counts[outcomes] == 1, 'transition')
    else:
        t['noise' if m.startswith('null') else 'cut' if m in ('cut', 'partial') else 'positive'] = 1
        t['removed'] = counts['ids_removed']
    return msg, t


def collect(root, build, action):
    check(not root.is_relative_to(ROOT) and not build.is_relative_to(ROOT), 'external only')
    key = pin(build, FILES)
    saved = (build/'pin').read_text()
    check(saved == key or (saved == first_pin(key) and action != 'run'), 'build drift')
    if action == 'run':
        root.mkdir(mode=0o700)
    expected = {f'{n}-{m}' for n, m, _ in roster()}
    seen, messages, waves = set(), {}, {}
    total = Counter()
    labels = [f'{n}-{m}' for n, m, _ in roster()]
    present = {f.name for f in root.iterdir()}
    check(present == set(labels[:len(present)]), 'noncontiguous archive')
    for n, m, first in roster():
        p = root/f'{n}-{m}'
        if not p.exists():
            if action == 'verify':
                raise ValueError('incomplete archive')
            cw49.capture(p, build, key, n, m, first)
        k, seed, mode, arm, h, rows = json.loads((p/'row.json').read_text())
        if k != key:
            check(k == saved == first_pin(key) and (n, m) == (26142604, 'clean') and
                  h == '6dc3244ba189ffd687669e6ec69cea99de6e3cae018b68e60a893bb87ab93e8f',
                  'earlier scorer scope')
        check((seed, mode, arm) == (n, m, first) and len(rows) == 2 and
              h not in seen and digest(p/'wave') == h, 'identity')
        seen.add(h)
        w = waves.setdefault(n, {})
        w[m] = array('d', (p/'wave').read_bytes())
        samples(w, m)
        try:
            msg, t = inspect(rows, n, m, h)
        except Exception:
            print('HOLD at', n, m, 'prior only', dict(total), flush=True)
            raise
        check(messages.setdefault(n, msg) == msg, 'payload drift')
        total['peak'] = max(total['peak'], t.pop('peak'))
        total.update(t)
        if m == 'null' and n % 2:
            cw49.cw45.common(waves[n-1]['null'], w['null'], messages[n-1], msg)
        if m == 'combined' and n % 2:
            print('draw', n-1, dict(total), flush=True)
            check(total['pairs'] == 20 and total['positive'] == total['noise'] == total['cut'] == 4,
                  'coverage')
            check(2*(total['cw49_ns']+total['observer_ns']) <= 3*total['native_ns'], 'CPU')
            total.clear()
    check(len(seen) == len(expected) and len({m[:14] for m in messages.values()}) == len(SEEDS),
          'incomplete')
    print('INCONCLUSIVE: no shared wrong end', flush=True)
    return 3


if __name__ == '__main__':
    if sys.argv[1] == 'build':
        check(len(sys.argv) == 6, 'build arguments')
        build(*(Path(p).resolve() for p in sys.argv[2:]))
    else:
        check(len(sys.argv) == 4 and sys.argv[1] in ('run', 'verify', 'resume'), 'usage')
        sys.exit(collect(Path(sys.argv[2]).resolve(), Path(sys.argv[3]).resolve(), sys.argv[1]))
