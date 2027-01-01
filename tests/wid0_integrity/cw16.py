# SPDX-License-Identifier: GPL-3.0-or-later
"""CW16. Frozen CW07 whole-message retry on CW15 marker bursts."""
from array import array
from collections import Counter
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

import cw07
import cw15
from cw01_stock import check, HERE, ROOT, PINS
from cw02 import digest, pin

FILES = cw15.FILES + ('cw16.py',)
OBSERVER = {
    **cw15.OBSERVER,
    'main.cpp': '539de15227af8b6e5a53f9ba40605e64da0b7affca69608b726847d9f53e1573',
    'm110d/appd_rx.h': 'e603a528a24280cfa8de8e4cacbd73f0ca5bb78696b4328dfca977de3e91ba16',
}
HASHES = {
    'both': '108e64e47db72e6d66767bcef57da92bb3329dd5195b99a475890eb1f679c0f1',
    'clean': '0dc6edb6af78ae428438d6f9652d28c3b09b5f445acfa87e6a53c85a4d78909a',
    'cut': '9ee8ac55f75fcaef83ece195118be9e22f84a32295011374f59491f5ea2ade9a',
    'dual': '73e81ac5faa216f1061c3b995ae34be1e914908503ee7b43b1ce398992def8f6',
    'marker': 'c96fdc05f3c73bca5c765d3b736f5c05f469038cd0b781c62e23501de52c0171',
    'null': '663fb8a4635dd51322384dc21826cff8eef726f6aa8a103eeea2e4a5e79eca93',
    'nullcw': '59c58ef7b648102af4d6f6ff336e94eeccc73766d633cf88350080e0e4dca875',
    'other': 'c85e7d75317bc8dd18a7b9d4f824f7d0c77ab11d5e75231d5f4b37c91dbf6320',
    'third': '168a64f97b266617e6d569f970b5bbf1bd19801972cf774ee50ede2fb1293721',
}


def build(out, source):
    check(not out.exists() and not source.is_relative_to(ROOT), 'external build')
    check((source/'pin').read_text() == pin(source, cw07.FILES), 'observer')
    for name, sha in OBSERVER.items():
        check(digest(source/name) == sha, name)
    for path, sha in PINS.items():
        def git(*args):
            return subprocess.check_output(['git', '-C', ROOT, *args], text=True).strip()
        check(git('rev-parse', 'HEAD:'+path) == sha and not git('status', '--porcelain', '--', path), path)
    out.mkdir(mode=0o700)
    s = (source/'main.cpp').read_text()
    i = s.index('\n        if (mode == "late"')
    j = s.index(' else if (mode != "cut"', i)
    (out/'main.cpp').write_text(s[:i]+cw15.PULSE+s[j:])
    tree = ROOT/'third_party/m110-modem/src'
    subprocess.run(['g++', '-O2', '-ffp-contract=off', '-std=c++17', '-static', '-pthread',
                    '-I'+str(source), '-I'+str(tree), '-I'+str(HERE), out/'main.cpp',
                    '-o', out/'pair'], check=True, timeout=70)
    (out/'pin').write_text(pin(out, FILES))


def roster(group):
    check(group in (0, 1), 'group')
    for seed in ((26129104, 26129204) if group else (26128804,)):
        for mode in cw15.MODES:
            yield seed, mode


def match(old, n, m, sha, lines):
    prior = old/f'{n}-{m}'
    k, z, mode, h, previous = json.loads((prior/'row.json').read_text())
    check(k.split()[1:] == [digest(HERE/f) for f in cw15.FILES], 'CW15 source')
    check((z, mode, h) == (n, m, sha) and sha == HASHES[m] == digest(prior/'wave'),
          'retained signal')
    def stock(r):
        return r[0].split()[0], r[1], [t for t in r[4:] if t.startswith('0 ')]
    check(previous[0].split()[-2] == '0' and stock(lines) == stock(previous), 'stock drift')


def gate(group, pairs, totals):
    check(len(pairs) == 1+group and totals['records'] == 9*(1+group)
          and all(set(row) == set(cw15.MODES) for row in pairs.values()), 'coverage')
    check(totals['extra_ns']*2 <= totals['base_ns'] and totals['rss'] <= 65536, 'cost')
    if not group:
        row = pairs[26128804]
        check(row['dual'] == row['third'] == 'EE' and
              row['marker'][0] == row['both'][0] == 'M', 'selected outcomes')
        return row['marker'] == row['both'] == 'ME'
    return any('ME' in (r['marker'], r['both']) for r in pairs.values())


def run_group(out, build, old, group, key, verify, seen, messages):
    totals, signals, rows = Counter(), {}, {}
    for n, m in roster(group):
        folder = out/f'{n}-{m}'
        if not verify and not folder.exists():
            with TemporaryDirectory(dir=out) as tmp:
                stage = Path(tmp)/'row'
                stage.mkdir()
                wave = stage/'wave'
                proc = subprocess.run([build/'pair', str(n), m, '01', wave], text=True,
                                      capture_output=True, timeout=20, check=True)
                check(not proc.stderr, 'stderr')
                row = [key, n, m, digest(wave), proc.stdout.splitlines()]
                (stage/'row.json').write_text(json.dumps(row))
                os.rename(stage, folder)
        k, seed, exposure, sha, lines = json.loads((folder/'row.json').read_text())
        check((k, seed, exposure) == (key, n, m) and sha not in seen
              and digest(folder/'wave') == sha, 'identity')
        seen.add(sha)
        msg = lines[0].split()[0]
        check(messages.setdefault(n, msg) == msg and len(set(messages.values())) == len(messages),
              'payload pairing')
        if not group:
            match(old, n, m, sha, lines)
        if m in cw15.PRIMARY:
            signals.setdefault(n, {})[m] = array('d', (folder/'wave').read_bytes())
        print(n, m, end=' ', flush=True)
        counts, pair, activity, words = cw07.audit(n, m, lines)
        print(pair, activity, [r for r in words if r[1] == 3], flush=True)
        check(not counts['new_wrong'] and not counts['losses']
              and counts['accepted'] == counts['gains'], 'unsafe delivery')
        check(m not in ('other', 'dual', 'clean') or pair == 'EE', 'positive control')
        rows.setdefault(n, {})[m] = pair
        if m in cw15.PRIMARY:
            counts['primary_'+pair] = 1
        peak = max(totals['rss'], counts.pop('rss'))
        counts.pop('base_rss')
        totals.update(counts)
        totals['rss'] = peak
    for waves in signals.values():
        cw15.verify_pulse(waves)
    print(group, dict(totals), flush=True)
    return gate(group, rows, totals)


def collect(out, build, old, group, verify):
    check(group in (0, 1) and not out.is_relative_to(ROOT), 'scope')
    key = pin(build, FILES)
    check((build/'pin').read_text() == key, 'observer changed')
    if not verify:
        out.mkdir(mode=0o700, exist_ok=True)
    seen, messages = set(), {}
    for g in range(group+1):
        if not run_group(out, build, old, g, key, verify or g < group, seen, messages):
            print('HOLD: insufficient exact recoveries')
            return False
    return True


if __name__ == '__main__':
    out = Path(sys.argv[1]).resolve()
    check(not out.is_relative_to(ROOT), 'external data only')
    source = Path(sys.argv[2]).resolve()
    if sys.argv[3:] == ['build']:
        build(out, source)
    else:
        check(len(sys.argv) >= 5 and sys.argv[5:] in ([], ['--verify']), 'arguments')
        if not collect(out, source, Path(sys.argv[3]).resolve(), int(sys.argv[4]), bool(sys.argv[5:])):
            sys.exit(3)
