# SPDX-License-Identifier: GPL-3.0-or-later
"""CW22. Fresh transfer on the frozen CW21 observer, no delivery from copies."""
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
from cw06 import alternative, compatible, trace
import cw08
import cw19
import cw21
from cw19 import PRIMARY


def roster():
    for n in (26130104, 26130204):
        for m in (*PRIMARY, 'clean', 'other', 'cut', 'null', 'nullcw'):
            yield n, m


def inspect(n, m, lines, records):
    x = cw08.c.parse(lines[1])
    views = [alternative(s) for s in lines[2:4]]
    a, b = [v[2] for v in views]
    extra = any(v[1] for v in views)
    original = lines[:2]+lines[4:6]+[s for s in lines[6:] if not extra or s.startswith('0 ')]
    counts, _ = cw19.inspect(n, m, original, records)
    if extra:
        check(m in ('dip', 'third', 'combined') and not x.eom and cw08.c.target(x)
              and len(x.got) >= 10 and int(records[-2].split()[1]).bit_count() >= 2
              and [v[1] for v in views] == [40, 20], 'scope')
        truth = bytes.fromhex(lines[0].split()[0])
        stages = trace(lines[6:], truth, (x, a, b))
        for v in (a, b):
            check(not v.eom or (v.raw == x.raw and cw08.c.classify(v, truth) == 'E'
                  and v.got.startswith(x.got)), 'wrong observation')
        counts['inspected'] = 1
        counts['dual_exact'] = int(compatible(x, a, b))
        counts['combined_exact'] = int(m == 'combined' and compatible(x, a, b))
        print('copies', [(v[0], v[1], v[2].end) for v in views],
              [w for w in stages if w[0] and w[1] == x.blocks], flush=True)
    return counts, x


def passed(t):
    check(t['records'] == 18, 'coverage')
    check(2*(t['scan_ns']+t['extra_ns']) <= t['base_ns'] and t['rss'] <= 65536, 'cost')
    return t['combined_exact'] >= 1 and t['dual_exact'] == t['inspected']


def collect(out, build, verify):
    key = pin(build, cw21.FILES)
    check((build/'pin').read_text() == key, 'observer changed')
    key += ' '+digest(HERE/'cw22.py')
    if not verify:
        out.mkdir(mode=0o700, exist_ok=True)
    seen, messages = set(), {}
    totals, signals, rows = Counter(), {}, {}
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
        peak = max(totals['rss'], counts.pop('rss'))
        counts.pop('base_rss')
        totals.update(counts)
        totals['rss'] = peak
    for seed, waves in signals.items():
        cw19.verify_inputs(waves)
        totals['attributed'] += int(cw19.attributed(rows[seed], bytes.fromhex(messages[seed])))
    print(dict(totals), flush=True)
    return passed(totals)


if __name__ == '__main__':
    dest = Path(sys.argv[1]).resolve()
    check(not dest.is_relative_to(ROOT) and sys.argv[3:] in ([], ['--verify']), 'scope')
    if not collect(dest, Path(sys.argv[2]).resolve(), bool(sys.argv[3:])):
        sys.exit(3)
