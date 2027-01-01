# SPDX-License-Identifier: GPL-3.0-or-later
"""CW33. Screen native words before a gated missing-end retry."""
from array import array
from collections import Counter
from hashlib import sha256
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

from cw01_stock import HERE, ROOT, PINS, check
from cw02 import digest, pin
from cw02 import replace
import cw28
import cw30
import cw31
from cw30 import MODES, PRIMARY, SHORT

FILES = cw30.FILES + ('cw31.py', 'cw33_prefix.inc', 'cw33.py')
GROUPS = ((26132504,), (26132904, 26133004), (26133104, 26133204))
PINS32 = {
    'dual': ('4c729fd610d2a9e036bffea8fdfdbeee2f0dcaa48029ab684a227da9583f8468',
              'a1eb92f76d4c56d9ebec2494378545c555dc36692fea414599bf1ec8ebca0aac'),
    'dip': ('eefd38adfdc4711fb532e1c0ad5f14754c7be2c2d3cdcce04bbba3fcdea31287',
             '1a80550964a28af8807a3e1756dc5aa37855b1344a348117894a13747718d8c9'),
    'third': ('b3da708c164dadfdd71874f10988b913034087df084e8a689c7e8f3b055f5c80',
               'd848d92c2de4243634a0d9c622f072e75361ab70ecc3010acd3ac1192caa17d8'),
    'combined': ('3be714e9d0fe4cd40d216efa300d4f33608e0263ffb227f402606965c533c531',
                  'cfb9cfc5afca75ab15e83f331d21c77d699f73481fc42f7555ca28b6dc1ccdaf'),
    'brief': ('e745c50c14e59c446fe70ac7d39306f3c787158c7a106cfb2e961328fd6f335e',
               'f2a40a20c388ecd4374e90561e45d65d29bffdf4a1a6962d23d4975e853eb20c'),
    'briefdip': ('4138aa1f09767b9b86de8ea8846dc850ea0a07030e303098b6dcc227ea9a8d64',
                  '07fcbef8a7c0ec8ea82c850ebfd22b2d647b432a9b82d96e797d0fd643c3ce1b'),
}


def build(out, driver, channel, observer, source):
    check(not out.exists(), 'fresh build required')
    for path, sha in PINS.items():
        def git(*args):
            return subprocess.check_output(['git', '-C', ROOT, *args], text=True).strip()
        check(git('rev-parse', 'HEAD:'+path) == sha and not git('status', '--porcelain', '--', path), path)
    for directory, files, hashes in [
            (source, cw28.cw08.FILES, cw28.cw15.OBSERVER),
            (observer, cw28.cw18.FILES, cw28.cw19.SHADOW),
            (driver, cw28.FILES, {
                'main.cpp': 'b5c8154b4caecea33af390f767ff03cebdcb07ef3507f8ae32d52d30b1bcfe25',
                'm110d/appd_rx.h': '5bce7a6a3ad221080b246e13aaa5054b19cf2c233b6e3d0fd3c5cb055b14ab96'}),
            (channel, cw30.FILES, {
                'main.cpp': '3058352d1db0147c2bbd5b2950bbb1028fb47caf429eb7aaccbdeae86a700e8a'})]:
        check(not directory.is_relative_to(ROOT) and (directory/'pin').read_text() == pin(directory, files),
              'source or build drift')
        for name, sha in hashes.items():
            check(digest(directory/name) == sha, name)
    out.mkdir(mode=0o700)
    main = (channel/'main.cpp').read_text()
    anchor = 'using namespace m110d;'
    main = replace(main, anchor, anchor+'\n#include "cw33_prefix.inc"')
    main = replace(main, '    receiver.cw21_views(stock, test);',
                   """    const bool stable = cw33_prefix(stock, cw06_words);
    if (stable) receiver.cw21_views(stock, test);""")
    main = replace(main, '    print(0, 0, trial);',
                   '    print(0, 0, trial);\n    std::printf("prefix %d\\n", int(stable));')
    (out/'main.cpp').write_text(main)
    tree = ROOT/'third_party/m110-modem/src'
    subprocess.run(['g++', '-O2', '-ffp-contract=off', '-std=c++17', '-static', '-pthread',
                    '-I'+str(driver), '-I'+str(observer), '-I'+str(source), '-I'+str(tree), '-I'+str(HERE),
                    out/'main.cpp', '-o', out/'pair'], check=True, timeout=70)
    (out/'pin').write_text(pin(out, FILES))


def roster(group):
    check(group in range(len(GROUPS)), 'group')
    return [(n, m) for n in GROUPS[group] for m in (MODES if group else MODES[:6])]


def permitted(x, stages):
    native = [z for z in stages if z.startswith('0 ')]
    return (not x.eom and x.acq and x.attempt and x.raw == 17 and cw28.cw08.c.target(x)
            and x.blocks >= 2 and len(x.got) == x.blocks*5 and len(native) == x.blocks+1
            and cw31.stable(x.got, x.blocks, native))


def check_idle(completed, unchanged, active, stages):
    # Only the independent global observer can run on an existing end.
    # cw28.assess separately checks every global stage and both arms.
    check(not active and unchanged and (completed or all(v.startswith('0 ') for v in stages)),
          'screen bypass')


def build_matches(saved, key, n, m):
    if saved == key:
        return True
    # One already generated ordinary control, same binary and includes.
    old = key.split()
    old[-1] = '5be5628c97b3b46bad7a0d22061f0b552f4f562fbb746fc07a651d2d89e3ae88'
    return (n, m) == (26132504, 'dual') and saved == ' '.join(old)


def score(n, m, lines, records, sha, selected):
    prefix = lines[3]
    lines = lines[:3]+lines[4:]
    x = cw28.cw08.c.parse(lines[1])
    stages = lines[7:]
    if selected:
        native = [s for s in stages if s.startswith('0 ')]
        sig = '\n'.join([lines[0].split()[0], lines[1], *native, *records[:-1]])
        check((sha, sha256(sig.encode()).hexdigest()) == PINS32[m], 'CW32 drift')
    ready = permitted(x, stages)
    check(prefix == f'prefix {int(ready)}', 'prefix decision')
    active = any(int(v.split()[1]) for v in lines[3:5])
    if not ready:
        check_idle(x.eom, lines[1] == lines[2], active, stages)
    counts = cw28.assess(n, SHORT.get(m, m), lines, records)
    counts['permitted'] = int(ready)
    counts['filtered'] = int(active)
    return counts


def passed(t, group):
    if group:
        return cw30.passed(t)
    check(t['records'] == 6 and t['primary_EE'] == 3 and t['primary_MM']+t['primary_ME'] == 1
          and t['short_EE'] == t['short_MM'] == 1, 'selected controls')
    check(0 <= 2*(t['scan_ns']+t['extra_ns']) <= t['base_ns'] and 0 < t['rss'] <= 65536, 'cost')
    return t['matched_gains'] == 1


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
        check(build_matches(k, key, n, m) and (seed, exposure) == (n, m) and sha not in seen
              and digest(folder/'wave') == sha, 'identity')
        seen.add(sha)
        msg = lines[0].split()[0]
        check(messages.setdefault(n, msg) == msg and len(set(messages.values())) == len(messages),
              'payload pairing')
        if group and m in (*PRIMARY, *SHORT, 'null', 'nullcw'):
            samples = array('d')
            samples.frombytes((folder/'wave').read_bytes())
            signals.setdefault(n, {})[m] = samples
        print(n, m, end=' ', flush=True)
        counts = score(n, m, lines, records, sha, not group)
        totals['rss'] = max(totals['rss'], counts.pop('rss'))
        outcomes.setdefault(n, {})[m] = counts
        for tag in ('scan_ns', 'base_ns', 'extra_ns', 'records', 'permitted', 'filtered'):
            totals[tag] += counts[tag]
    for waves in signals.values():
        cw30.verify_inputs(waves)
    if group:
        totals.update(cw30.summarize(outcomes))
    else:
        selected = outcomes[GROUPS[0][0]]
        for mode, counts in selected.items():
            name = 'short_' if mode in SHORT else 'primary_'
            for pair in ('EE', 'MM', 'ME', 'WW'):
                totals[name+pair] += counts['actual_'+pair]
        totals['matched_gains'] = int(selected['combined']['actual_ME'] and
                                      all(selected[m]['actual_EE'] for m in PRIMARY[:-1]))
    print(group, dict(totals), flush=True)
    return passed(totals, group)


def collect(out, build, group, verify):
    check(group in range(len(GROUPS)), 'scope')
    key = pin(build, FILES)
    check((build/'pin').read_text() == key, 'pin')
    if not verify:
        out.mkdir(mode=0o700, exist_ok=True)
    seen, messages = set(), {}
    for g in range(group+1):
        if not group_run(out, build, g, key, seen, messages, verify or g < group):
            print('HOLD: no matched gain')
            return False
    return True


if __name__ == '__main__':
    dest = Path(sys.argv[1]).resolve()
    check(not dest.is_relative_to(ROOT), 'external data only')
    if len(sys.argv) == 7 and sys.argv[6] == 'build':
        build(dest, *(Path(v).resolve() for v in sys.argv[2:6]))
    else:
        check(len(sys.argv) >= 4 and sys.argv[4:] in ([], ['--verify']), 'arguments')
        if not collect(dest, Path(sys.argv[2]).resolve(), int(sys.argv[3]), bool(sys.argv[4:])):
            sys.exit(3)
