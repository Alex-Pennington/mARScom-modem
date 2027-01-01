# SPDX-License-Identifier: GPL-3.0-or-later
"""Test the unmodified CW07 retry at fixed 1638 Hz sweep onset."""
from array import array
from collections import Counter
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

from cw07 import superposition
import cw07 as c
from cw01_stock import ROOT, HERE, check
from cw02 import digest, pin

HASHES = {
    'dual': '48cbc0cef981be93acb07b5c6b141b6de79581f6a1dc55665b29d08a288e8e8a',
    'early': '4b0ae1c8ac388f584e6129a63465804d27ad62540b0c004c8b667578c46fdd4b',
    'late': '04ed009b67d360d225ff5a4bf72d307dd498fb35162d8a69db8e6a9283277e86',
    'full': 'edabddbbafb32fde9f63694fe231c437d3e1013c978eba1f022c99da751e97a4',
}


def roster(group):
    check(group in (0, 1, 2), 'group')
    if not group:
        for m in HASHES:
            yield 26127604, m
    else:
        for n in (26127704+200*group, 26127804+200*group):
            for m in (*HASHES, 'other', 'othercw', 'cut', 'null', 'nullcw'):
                yield n, m


def run_group(out, build, old, group, key, verify, seen):
    totals, signals, payloads, pairs = Counter(), {}, {}, {}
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
        check(payloads.setdefault(n, msg) == msg, 'pairing')
        if not group:
            prior = old/folder.name
            _, z, mode, h, rows = json.loads((prior/'row.json').read_text())
            check((z, mode, h) == (n, m, sha) and sha == HASHES[m] == digest(prior/'wave')
                  and msg == rows[0].split()[0] and lines[1] == rows[1] and rows[0].split()[-2] == '0', 'stock drift')
        if m in HASHES:
            samples = array('d')
            samples.frombytes((folder/'wave').read_bytes())
            signals.setdefault(n, {})[m] = samples
        counts, pair, activity, words = c.audit(n, m, lines)
        print(n, m, pair, activity, [r for r in words if r[1] == 2] if pair != 'EE' else '', flush=True)
        check(not counts['new_wrong'] and not counts['losses'] and
              counts['accepted'] == counts['gains'], 'unsafe delivery')
        check(m not in ('dual', 'other') or pair == 'EE', 'ordinary positive')
        pairs.setdefault(n, {})[m] = pair
        totals['pairs'] += 1
        totals[('primary_' if m in HASHES else 'other_')+pair] += 1
        for col in ('base_ns', 'extra_ns', 'gains', 'retries'):
            totals[col] += counts[col]
        totals['rss'] = max(totals['rss'], counts['rss'])
    for waves in signals.values():
        superposition(waves)
    check(len(set(payloads.values())) == len(signals) == (2 if group else 1)
          and totals['pairs'] == (18 if group else 4), 'coverage')
    print(group, dict(totals), flush=True)
    if not group:
        p = pairs[26127604]
        check(p['dual'] == p['early'] == 'EE' and p['late'][0] == p['full'][0] == 'M', 'retained')
        return p['late'] == p['full'] == 'ME'
    check(2*totals['extra_ns'] <= totals['base_ns'] and totals['rss'] <= 65536, 'cost')
    return bool(c.gain_seeds(pairs))


def collect(out, build, old, group, verify):
    check(group in (0, 1, 2) and not out.is_relative_to(ROOT), 'scope')
    key = pin(build, c.FILES)
    check((build/'pin').read_text() == key, 'observer changed')
    key += ' '+digest(HERE/'cw12.py')
    if not verify:
        out.mkdir(exist_ok=True)
    seen = set()
    for g in range(group+1):
        if not run_group(out, build, old, g, key, verify or g < group, seen):
            print('HOLD: insufficient matched gains')
            return False
    return True


if __name__ == '__main__':
    check(sys.argv[5:] in ([], ['--verify']), 'arguments')
    if not collect(*(Path(p).resolve() for p in sys.argv[1:4]), int(sys.argv[4]), bool(sys.argv[5:])):
        sys.exit(3)
