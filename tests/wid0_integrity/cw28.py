# SPDX-License-Identifier: GPL-3.0-or-later
"""CW28. Compare native and missing-end-only trial deliveries on disjoint inputs."""
from array import array
from collections import Counter
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

from cw01_stock import ROOT, HERE, PINS, check
from cw02 import digest, pin, replace
from cw06 import alternative
import cw08
import cw15
import cw18
import cw19
import cw21
import cw22
import cw27
from cw19 import PRIMARY

FILES = cw21.FILES + ('cw22.py', 'cw23.py', 'cw27.py', 'cw28_retry.inc', 'cw28.py')
GROUPS = ((26131304, 26131404), (26131504, 26131604))


def build(out, driver, observer, source):
    check(not out.exists() and not any(x.is_relative_to(ROOT) for x in (driver, observer, source)), 'build')
    for directory, files, hashes in [
            (source, cw08.FILES, cw15.OBSERVER),
            (observer, cw18.FILES, cw19.SHADOW),
            (driver, cw21.FILES, {
                'main.cpp': 'f7729583650387ed19c1006cd75bf06c9b22bbec040ee7951f4c76ee61e8f598',
                'm110d/appd_rx.h': 'efe95aa510ab1d7815bc642a970e9f27f9a42988bf1332854c4d2cc8f074d9b6'})]:
        check((directory/'pin').read_text() == pin(directory, files), 'pin')
        for name, sha in hashes.items():
            check(digest(directory/name) == sha, name)
    for path, sha in PINS.items():
        def git(*args):
            return subprocess.check_output(['git', '-C', ROOT, *args], text=True).strip()
        check(git('rev-parse', 'HEAD:'+path) == sha and not git('status', '--porcelain', '--', path), path)
    out.mkdir(mode=0o700)
    (out/'m110d').mkdir()
    h = (driver/'m110d/appd_rx.h').read_text()
    anchor = '    void cw21_views('
    h = replace(h, anchor, (HERE/'cw28_retry.inc').read_text()+'\n'+anchor)
    h = replace(h, '        probe.cw02_frames = 0;', """        probe.cw02_frames = 0;
        for (auto& bins : cw28_bins) bins.clear();""")
    h = replace(h, '                if (cw18_trace)', """                if (cw18_trace && (b+hop-start)%256 == 0)
                    cw28_bins[n == 512].push_back(hit ? center : 999);
                if (cw18_trace)""")
    anchor = '        std::fprintf(stderr, "activity '
    h = replace(h, anchor, """        cw28_active = (probe.cw02_frames & (probe.cw02_frames-1)) &&
                      windows[0] && windows[1] && 2*hits[0] >= windows[0] && 2*hits[1] >= windows[1];
"""+anchor)
    (out/'m110d/appd_rx.h').write_text(h)
    main = (driver/'main.cpp').read_text()
    anchor = '    receiver.cw21_views(stock, test);'
    main = replace(main, anchor, anchor+'\n    auto trial = receiver.cw28_trial(stock, test);')
    main = replace(main, '    print(0, 0, stock);', '    print(0, 0, stock);\n    print(0, 0, trial);')
    (out/'main.cpp').write_text(main)
    tree = ROOT/'third_party/m110-modem/src'
    subprocess.run(['g++', '-O2', '-ffp-contract=off', '-std=c++17', '-static', '-pthread',
                    '-I'+str(out), '-I'+str(observer), '-I'+str(source), '-I'+str(tree), '-I'+str(HERE),
                    out/'main.cpp', '-o', out/'pair'], check=True, timeout=70)
    (out/'pin').write_text(pin(out, FILES))


def roster(group):
    check(group in range(len(GROUPS)), 'group')
    for n in GROUPS[group]:
        for mode in (*PRIMARY, 'clean', 'other', 'cut', 'null', 'nullcw'):
            yield n, mode


def expected(x, views, words, records):
    a, b = (v[2] for v in views)
    if not cw27.supported(x, a, b, words, cw18.evidence(records)):
        return x
    native = [line.split() for line in words if line.startswith('0 ')]
    check(x.acq and x.attempt and cw08.c.target(x) and len(native) == x.blocks+1, 'stock scope')
    _, _, _, weak, first, second, _ = native[-1]
    check(weak == '1' and min(int(first), int(second)) >= 0 and first != second, 'trigger')
    check([v[1] for v in views] == [40, 20] and a.blocks == b.blocks and a.blocks > x.blocks,
          'local views')
    return x._replace(eom=1, end=a.end, blocks=a.blocks, got=a.got)


def assess(n, m, lines, records):
    trial = cw08.c.parse(lines[2])
    original = lines[:2]+lines[3:]
    x = cw08.c.parse(lines[1])
    views = [alternative(v) for v in original[2:4]]
    check(trial == expected(x, views, original[6:], records), 'decision drift')
    # Only the scorer uses the transmitted bytes and channel labels.
    counts, _ = cw22.inspect(n, m, original, records)
    if m in PRIMARY:
        truth = bytes.fromhex(lines[0].split()[0])
        pair = cw08.c.classify(x, truth)+cw08.c.classify(trial, truth)
        check(x == trial or (pair == 'ME' and trial.got.startswith(x.got)), 'unsafe delivery')
        counts['actual_'+pair] = 1
        counts['gain_'+m] = int(pair == 'ME')
        if x != trial:
            print('added', m, x.blocks, trial.end, flush=True)
    else:
        check(x == trial, 'control change')
    return counts


def passed(t):
    check(t['records'] == 18 and sum(t['actual_'+k] for k in ('EE', 'WW', 'MM', 'ME')) == 8,
          'coverage')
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
        counts = assess(n, m, lines, records)
        if m in PRIMARY:
            outcomes.setdefault(n, {})[m] = counts
        peak = max(totals['rss'], counts.pop('rss'))
        counts.pop('base_rss')
        totals.update(counts)
        totals['rss'] = peak
    for seed, waves in signals.items():
        cw19.verify_inputs(waves)
        o = outcomes[seed]
        if o['combined']['actual_ME'] and all(o[m]['actual_EE'] for m in PRIMARY[:-1]):
            totals['matched_gains'] += 1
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
