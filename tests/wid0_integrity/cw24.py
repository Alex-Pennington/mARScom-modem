# SPDX-License-Identifier: GPL-3.0-or-later
"""CW24. Fresh transfer on the frozen CW23 observer, no delivery from copies."""
from array import array
from collections import Counter
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

from cw01_stock import check, HERE, ROOT
from cw02 import pin, digest
import cw19
import cw23
from cw19 import PRIMARY


def roster():
    for n in (26130304, 26130404):
        for m in (*PRIMARY, 'clean', 'other', 'cut', 'null', 'nullcw'):
            yield n, m


def inspect(n, m, lines, records):
    counts, x = cw23.observe(n, m, lines, records)
    if counts['inspected']:
        check(m in ('dip', 'third', 'combined') and counts['eligible_wrong']
              and counts['stable'] and x.got[:10] == bytes.fromhex(lines[0].split()[0])[:10],
              'exact flag, unstable observation or unsupported word')
        counts['combined_stable'] = int(m == 'combined')
    return counts, x


def passed(t):
    check(t['records'] == 18 and sum(t['primary_'+k] for k in ('EE', 'WW', 'MM')) == 8,
          'coverage')
    check(2*(t['scan_ns']+t['extra_ns']) <= t['base_ns'] and t['rss'] <= 65536, 'cost')
    return (t['stable'] == t['inspected'] and t['combined_stable'] > 0
            and t['attributed_stable'] > 0)


def collect(out, build, verify):
    key = pin(build, cw23.FILES)
    check((build/'pin').read_text() == key, 'observer changed')
    key += ' '+digest(HERE/'cw24.py')
    if not verify:
        out.mkdir(mode=0o700, exist_ok=True)
    seen, messages = set(), {}
    totals, signals, rows = Counter(), {}, {}
    combined = set()
    for n, m in roster():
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
        counts, x = inspect(n, m, lines, records)
        rows.setdefault(n, {})[m] = x
        if counts['combined_stable']:
            combined.add(n)
        peak = max(totals['rss'], counts.pop('rss'))
        counts.pop('base_rss')
        totals.update(counts)
        totals['rss'] = peak
    for seed, waves in signals.items():
        cw19.verify_inputs(waves)
        if cw19.attributed(rows[seed], bytes.fromhex(messages[seed])):
            totals['attributed'] += 1
            totals['attributed_stable'] += int(seed in combined)
    print(dict(totals), flush=True)
    return passed(totals)


if __name__ == '__main__':
    dest = Path(sys.argv[1]).resolve()
    check(not dest.is_relative_to(ROOT) and sys.argv[3:] in ([], ['--verify']), 'scope')
    if not collect(dest, Path(sys.argv[2]).resolve(), bool(sys.argv[3:])):
        sys.exit(3)
