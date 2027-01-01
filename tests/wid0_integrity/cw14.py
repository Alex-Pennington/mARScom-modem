# SPDX-License-Identifier: GPL-3.0-or-later
"""Fresh transfer of the CW08 shadow rule. Stock delivery only."""
from array import array
from collections import Counter
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

from cw07 import superposition
import cw08 as c
from cw01_stock import ROOT, HERE, check
from cw02 import digest, pin

PRIMARY = ('dual', 'early', 'late', 'full')
MODES = (*PRIMARY, 'other', 'othercw', 'cut', 'null', 'nullcw')


def roster(group):
    check(group in (0, 1), 'group')
    for n in (26128304+200*group, 26128404+200*group):
        for m in MODES:
            yield n, m


def score(n, m, lines):
    counts, pair, activity, words = c.audit(n, m, lines)
    stock = c.c.parse(lines[1])
    control = m not in PRIMARY
    check(not counts['new_wrong'] and not counts['losses']
          and counts['proposed'] == counts['corrected'], 'unsafe proposal')
    check(m not in ('dual', 'other') or pair == 'EE', 'ordinary positive')
    if control:
        check(not counts['confirmed'] and not counts['retries']
              and not counts['proposed'], 'control activation')
    else:
        native = (c.c.target(stock) and stock.raw == 17 and stock.attempt and stock.eom
                  and stock.end == 120 and len(stock.got) == 15)
        wrong = pair[0] == 'W'
        counts['wrong'] = int(wrong)
        counts['native_wrong'] = int(wrong and native)
        counts['eligible_wrong'] = int(wrong and native and counts['confirmed'])
        counts['active_wrong'] = int(counts['eligible_wrong'] and counts['retries'] == 2)
        if counts['proposed']:
            check(counts['active_wrong'] and counts['paired_ends'] and pair == 'WE',
                  'unconfirmed proposal')
        counts['primary_'+pair] = 1
    return counts, pair, activity, words


def transfer(totals):
    check(totals['records'] == 18 and all(totals[m+'_EE'] == 2 for m in ('dual', 'other')),
          'coverage')
    check(2*totals['extra_ns'] <= totals['base_ns'] and totals['rss'] <= 65536, 'cost')
    return bool(totals['late_WE'] + totals['full_WE'])


def run_group(out, build, group, key, verify, seen, messages):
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
        if m in PRIMARY:
            samples = array('d')
            samples.frombytes((folder/'wave').read_bytes())
            signals.setdefault(n, {})[m] = samples
        print(n, m, end=' ', flush=True)
        counts, pair, activity, words = score(n, m, lines)
        print(pair, activity, [r for r in words if r[1] == 2] if pair != 'EE' else '', flush=True)
        peak = max(totals['rss'], counts.pop('rss'))
        counts.pop('base_rss')
        totals.update(counts)
        totals['rss'] = peak
    for waves in signals.values():
        superposition(waves)
    print(group, dict(totals), flush=True)
    return transfer(totals)


def collect(out, build, group, verify):
    check(group in (0, 1) and not out.is_relative_to(ROOT), 'scope')
    key = pin(build, c.FILES)
    check((build/'pin').read_text() == key, 'observer changed')
    key += ' '+digest(HERE/'cw14.py')
    if not verify:
        out.mkdir(mode=0o700, exist_ok=True)
    seen, messages = set(), {}
    for g in range(group+1):
        if not run_group(out, build, g, key, verify or g < group, seen, messages):
            print('HOLD: no matched late or full correction')
            return False
    return True


if __name__ == '__main__':
    check(len(sys.argv) >= 4 and sys.argv[4:] in ([], ['--verify']), 'arguments')
    if not collect(*(Path(p).resolve() for p in sys.argv[1:3]), int(sys.argv[3]), bool(sys.argv[4:])):
        sys.exit(3)
