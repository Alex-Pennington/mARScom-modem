# SPDX-License-Identifier: GPL-3.0-or-later
"""Fixed-trajectory test, sharing a fingerprinted CW07 binary."""
from array import array
from collections import Counter
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

from cw01_stock import ROOT, check
from cw02 import digest, pin
import cw07
from cw07 import audit

OLD = 26126306
WAVES = {
    'dual': '329198d67ab6d0fe60d6c2c37394d718abb4a196ee520aef2d5ef6b2060c96da',
    'late': 'd2b59f3eb4f3f56a01486081559110da2be1a19f432721befc85b7b2cff5326f',
}


def roster(group):
    check(group in (0, 1, 2), 'group')
    if not group:
        for mode in WAVES:
            yield OLD, mode
    else:
        for n in (26126306+group*200, 26126406+group*200):
            for mode in ('dual', 'early', 'late', 'full', 'clean', 'cut', 'other', 'othercw', 'null', 'nullcw'):
                yield n, mode


def group_run(old, out, key, group, seen, verify):
    total = Counter()
    pairs, signals, payloads = {}, {}, {}
    for n, m in roster(group):
        folder = out/f'{n}-{m}'
        if not verify and not folder.exists():
            with TemporaryDirectory(dir=out) as tmp:
                tmp = Path(tmp)
                complete = tmp/'done'
                complete.mkdir()
                wave = complete/'wave'
                proc = subprocess.run([out.parent/'cw07'/'pair', str(n), m, '01', wave], check=True,
                                      capture_output=True, text=True, timeout=20)
                check(not proc.stderr, 'stderr')
                row = [key, n, m, digest(wave), proc.stdout.splitlines()]
                (complete/'row.json').write_text(json.dumps(row))
                os.rename(complete, folder)
        k, seed, mode, sha, lines = json.loads((folder/'row.json').read_text())
        wave = folder/'wave'
        check((k, seed, mode) == (key, n, m) and digest(wave) == sha and sha not in seen, 'identity')
        if not group:
            _, prev, tag, h, native = json.loads((old/f'{n}-{m}'/'row.json').read_text())
            check((prev, tag, h) == (n, m, sha) and sha == WAVES[m]
                  and native[0].split()[0] == lines[0].split()[0]
                  and native[1] == lines[1] and native[4:] == lines[4:4+len(native[4:])], 'prior')
        seen.add(sha)
        if m in ('dual', 'early', 'late', 'full'):
            a = array('d')
            a.frombytes(wave.read_bytes())
            signals.setdefault(n, {})[m] = a
        payload = lines[0].split()[0]
        check(payloads.setdefault(n, payload) == payload, 'unpaired payloads')
        counts, pair, activity, words = audit(n, m, lines)
        pairs.setdefault(n, {})[m] = pair
        for field in ('base_rss', 'rss'):
            total[field] = max(total[field], counts.pop(field))
        total.update(counts)
        print(n, m, pair, activity, words if pair in ('ME', 'WW') else '', flush=True)
        check(not counts['new_wrong'] and not counts['losses'] and
              counts['accepted'] == counts['gains'], 'unsafe change')
    if group == 0:
        check(total['records'] == 2 and pairs[OLD]['dual'] == 'EE'
              and pairs[OLD]['late'] in ('MM', 'ME'), 'retained')
        print(group, dict(total), flush=True)
        return bool(total['gains'])
    for waves in signals.values():
        cw07.superposition(waves)
    check(len(signals) == 2 and total['records'] == 20 and len(set(payloads.values())) == 2, 'coverage')
    gained = [s for s, items in pairs.items() if items['dual'] == 'EE' and items['late'] == 'ME']
    print(group, dict(total), 'matched late gain seeds', gained, flush=True)
    return bool(gained)


def collect(parent, group, verify):
    out, old, binary = (parent/name for name in ('cw09', 'cw08', 'cw07'))
    check(group in (0, 1, 2) and not parent.is_relative_to(ROOT), 'external group')
    check(pin(binary, cw07.FILES) == (binary/'pin').read_text(), 'changed build')
    key = pin(binary, cw07.FILES+('cw09.py',))
    if not verify:
        out.mkdir(mode=0o700, exist_ok=True)
    seen = set()
    for g in range(group+1):
        if not group_run(old, out, key, g, seen, verify or g < group):
            print('HOLD: insufficient paired gain')
            return False
    return True


if __name__ == '__main__':
    check(sys.argv[3:] in ([], ['--verify']), 'arguments')
    if not collect(Path(sys.argv[1]).resolve(), int(sys.argv[2]), bool(sys.argv[3:])):
        sys.exit(3)
