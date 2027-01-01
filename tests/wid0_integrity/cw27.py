# SPDX-License-Identifier: GPL-3.0-or-later
"""CW27. Test a globally active miss on the unchanged CW21 observer."""
from array import array
from collections import Counter
from hashlib import sha256
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

from cw01_stock import check, HERE, ROOT
from cw02 import pin, digest
from cw06 import alternative, compatible
import cw08
import cw18
import cw19
import cw22
import cw23
import cw21
from cw19 import PRIMARY


PINS26 = {
    'dual': ('d3b5dbe80637639a14e742850611d9d003bf8fd77e51014612c7462476c089e7',
             '9df2092a2d32df33e87334f022bd9fd600d71a4da8b29ba0c709500467f14560'),
    'dip': ('6c0d3572f4da47709a9d323f19069a5f06f7c2e6ac2917781c5afc85d60f8aed',
            '35c649d09104c2518c5e22a25e4be29e4b7416f274e1c52800ea05bcf2ece338'),
    'third': ('242cc3aae3f2ab4b008d3d03fd2a272ac18b578fd40d06ebabe30b825599ea74',
              'e2c92980d14194937f51162e5c3a16f9ea9387d3cf9ba4cc3fd6715cc5f1774d'),
    'combined': ('9743684a50599e67a41603b2d3d554e4924d2f3b7c0cd1480d992d5f3055286b',
                 '8dcc25f40b903f6cdbcf9248e31aed71dc03f929fa9e53417dbcfff7b522a665'),
}


def roster():
    for m in PRIMARY:
        yield 26130904, m


def supported(x, a, b, stages, evidence):
    mask, length, both, _, _ = evidence
    if not (mask.bit_count() >= 2 and length >= 8 and both and not x.eom
            and x.raw == 17 and x.blocks >= 2 and len(x.got) == 5*x.blocks
            and compatible(x, a, b) and len(a.got) == len(x.got)+5
            and a.raw == b.raw == x.raw):
        return False
    # No truth or case label. Require stable words in both local copies.
    for arm in (1, 2):
        words = [s.split()[-3:] for s in stages if s.startswith(str(arm)+' ')]
        if len(words) <= x.blocks or set(map(int, words[x.blocks])) != {int.from_bytes(a.got[-5:], 'big')}:
            return False
    return True


def inspect(n, m, lines, records, sha):
    stock = [v for v in lines[6:] if v.startswith('0 ')]
    sig = '\n'.join([lines[0].split()[0], lines[1], *stock, *records[:-1]])
    check((sha, sha256(sig.encode()).hexdigest()) == PINS26[m], 'CW26 drift')
    x = cw08.c.parse(lines[1])
    a, b = [alternative(v)[2] for v in lines[2:4]]
    ready = supported(x, a, b, lines[6:], cw18.evidence(records))
    counts, _ = cw22.inspect(n, m, lines, records)
    check(not counts['inspected'] or m == 'combined', 'control activation')
    check(not ready or (counts['combined_exact'] and a.got == bytes.fromhex(lines[0].split()[0])),
          'unsafe observation')
    counts['supported'] = int(ready)
    return counts, x


def passed(t):
    check(t['records'] == 4 and t['primary_EE'] == 3 and t['combined_MM'] == 1, 'coverage')
    check(2*(t['scan_ns']+t['extra_ns']) <= t['base_ns'] and t['rss'] <= 65536, 'cost')
    return t['supported'] == t['inspected'] == 1


def collect(out, build, verify):
    key = pin(build, cw21.FILES)
    check((build/'pin').read_text() == key, 'observer changed')
    key += ' '+' '.join(digest(HERE/f) for f in ('cw22.py', 'cw23.py', 'cw27.py'))
    if not verify:
        out.mkdir(mode=0o700, exist_ok=True)
    seen, messages = set(), {}
    totals, signals = Counter(), {}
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
        counts, _ = inspect(n, m, lines, records, sha)
        peak = max(totals['rss'], counts.pop('rss'))
        counts.pop('base_rss')
        totals.update(counts)
        totals['rss'] = peak
    cw23.matched(signals[26130904])
    print(dict(totals), flush=True)
    return passed(totals)


if __name__ == '__main__':
    dest = Path(sys.argv[1]).resolve()
    check(not dest.is_relative_to(ROOT) and sys.argv[3:] in ([], ['--verify']), 'scope')
    if not collect(dest, Path(sys.argv[2]).resolve(), bool(sys.argv[3:])):
        sys.exit(3)
