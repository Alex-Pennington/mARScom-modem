# SPDX-License-Identifier: GPL-3.0-or-later
"""CW20. No substitution. Withhold a complete message or preserve the original result."""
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

FILES = cw19.FILES + ('cw20_veto.inc', 'cw20.py')
GROUPS = ((26129604,), (26129704, 26129804), (26129904, 26130004))
BASE = '0a26225947db462b74d4a64471c94181c684b695d38453b4ee34cc9a6145c3f8'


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
    anchor = '    inline static thread_local bool cw18_trace = false;'
    h = replace(h, anchor, (HERE/'cw20_veto.inc').read_text()+anchor)
    h = replace(h, '        probe.cw02_frames = 0;', """        probe.cw02_frames = 0;
        cw20_narrow.clear();
        cw20_wide.clear();""")
    h = replace(h, '                if (cw18_trace)', """                if (cw18_trace && (b+hop-start)%256 == 0)
                    (n == 256 ? cw20_narrow : cw20_wide).push_back(hit ? center : 999);
                if (cw18_trace)""")
    h = replace(h, '        std::fprintf(stderr, "activity ', '        cw20_frames = probe.cw02_frames;\n        std::fprintf(stderr, "activity ')
    (out/'m110d/appd_rx.h').write_text(h)
    main = (driver/'main.cpp').read_text()
    main = replace(main, '    receiver.observe18(stock);', """    receiver.observe18(stock);
    auto trial = stock;
    if (receiver.cw20_withhold(stock)) {
        trial.eom = false;
        trial.eom_bit = -1;
        trial.bytes.clear();
    }""")
    main = replace(main, '    print(0, 0, stock);', '    print(0, 0, stock);\n    print(0, 0, trial);')
    (out/'main.cpp').write_text(main)
    tree = ROOT/'third_party/m110-modem/src'
    subprocess.run(['g++', '-O2', '-ffp-contract=off', '-std=c++17', '-static', '-pthread',
                    '-I'+str(out), '-I'+str(observer), '-I'+str(source), '-I'+str(tree), '-I'+str(HERE),
                    out/'main.cpp', '-o', out/'pair'], check=True, timeout=70)
    (out/'pin').write_text(pin(out, FILES))


def roster(group):
    check(group in range(3), 'group')
    for n in GROUPS[group]:
        for mode in (*PRIMARY, 'clean', 'other', 'cut', 'null', 'nullcw'):
            yield n, mode


def flag(x, stages, trace):
    # Independent Python check of the C++ trial. No truth or exposure label.
    mask = int(trace[-2].split()[1])
    if not (cw08.c.target(x) and x.raw == 17 and x.attempt and x.eom
            and x.end == 8*len(x.got) and len(x.got) >= 15 and mask.bit_count() >= 2):
        return False
    active = {}
    for v in trace[:-2]:
        n, t, center, hit = map(int, v.split())
        if hit:
            active[n, t] = center
    positions = {t: z for (n, t), z in active.items() if n == 512 and
                 (256, t) in active and abs(2*active[256, t]-z) <= 2}
    stock = [line.split() for line in stages if line.startswith('0 ')]
    for j in range(2, len(x.got)//5):
        _, q, alt, weak, a, b, c = stock[j]
        if not (.25 <= float(q) < .32 and alt == weak == '0' and a != b == c
                and min(int(a), int(b)) >= 0 and int(c) == int.from_bytes(x.got[5*j:5*j+5], 'big')):
            continue
        for start in range(20*j, 20*j+13):
            z = [positions.get(i*256) for i in range(start, start+8)]
            if None not in z and all(abs(u-v) <= 1 for u, v in zip(z, z[1:])):
                return True
    return False


def match(old, n, m, sha, lines, records):
    directory = old/f'{n}-{m}'
    k, z, mode, h, prior, prev_trace = json.loads((directory/'row.json').read_text())
    check(k.split()[1:] == [digest(HERE/f) for f in cw19.FILES], 'CW19 sources')
    check((z, mode, h) == (n, m, sha) and digest(directory/'wave') == h, 'CW19 audio')
    check(prior[0].split()[0] == lines[0].split()[0] and prior[1:] == lines[1:]
          and prev_trace[:-1] == records[:-1], 'CW19 drift')


def assess(n, m, lines, records):
    x = cw08.c.parse(lines[1])
    trial = cw08.c.parse(lines[2])
    veto = flag(x, lines[5:], records)
    expected = x._replace(eom=0, end=-1, got=b'') if veto else x
    check(trial == expected, 'trial mismatch')
    # Score only after both decisions. CW19 also validates all controls and trace fields.
    counts, _ = cw19.inspect(n, m, lines[:2]+lines[3:], records)
    if m in PRIMARY:
        truth = bytes.fromhex(lines[0].split()[0])
        pair = cw08.c.classify(x, truth)+cw08.c.classify(trial, truth)
        counts['actual_'+pair] = 1
        check(not veto or pair == 'WM', 'lost exact or unsafe change')
    else:
        check(not veto, 'control veto')
    counts['prevented'] = int(veto)
    return counts


def group_run(out, build, old, group, key, seen, messages, verify):
    totals, signals = Counter(), {}
    for n, m in roster(group):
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
        if m in (*PRIMARY, 'null', 'nullcw'):
            samples = array('d')
            samples.frombytes((folder/'wave').read_bytes())
            signals.setdefault(n, {})[m] = samples
        print(n, m, end=' ', flush=True)
        if group == 0:
            match(old, n, m, sha, lines[:2]+lines[3:], records)
        counts = assess(n, m, lines, records)
        peak = max(totals['rss'], counts.pop('rss'))
        counts.pop('base_rss')
        totals.update(counts)
        totals['rss'] = peak
    for waves in signals.values():
        cw19.verify_inputs(waves)
    print(group, dict(totals), flush=True)
    check(totals['records'] == 9*len(GROUPS[group]), 'coverage')
    check(2*(totals['scan_ns']+totals['extra_ns']) <= totals['base_ns'] and totals['rss'] <= 65536, 'cost')
    if not group:
        check(totals['actual_EE'] == 3 and totals['eligible_wrong'] == 1, 'selected baseline')
    return totals['prevented'] > 0


def collect(out, build, old, group, verify):
    check(group in range(3), 'scope')
    key = pin(build, FILES)
    check((build/'pin').read_text() == key, 'pin')
    if not verify:
        out.mkdir(mode=0o700, exist_ok=True)
    seen, messages = set(), {}
    for g in range(group+1):
        if not group_run(out, build, old, g, key, seen, messages, verify or g < group):
            print('HOLD: no wrong prevented')
            return False
    return True


if __name__ == '__main__':
    dest = Path(sys.argv[1]).resolve()
    check(not dest.is_relative_to(ROOT), 'external data only')
    if len(sys.argv) == 6 and sys.argv[5] == 'build':
        build(dest, *(Path(v).resolve() for v in sys.argv[2:5]))
    else:
        check(len(sys.argv) >= 5 and sys.argv[5:] in ([], ['--verify']), 'arguments')
        if not collect(dest, *(Path(v).resolve() for v in sys.argv[2:4]), int(sys.argv[4]), bool(sys.argv[5:])):
            sys.exit(3)
