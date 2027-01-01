# SPDX-License-Identifier: GPL-3.0-or-later
"""Counterfactual second-word veto. No receiver result is edited."""
from array import array
from collections import Counter
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

import cw05 as base
from cw07 import superposition
import cw08 as c
from cw01_stock import ROOT, HERE, check
from cw02 import digest, pin

HASHES = {
    'dual': 'd370fe135f2ed2725c46f2f745bbdb3d75ab0910dc4d5df028fa6d586cb8a902',
    'early': '218d4b83e713abe5cc20f36aabfee41392dea6348e5c32f1c14591f5299c0ece',
    'late': '96973c80636d55de7190222ac296a422898826c3aa074f0ee477176a3d0920bc',
    'full': '5156a7a65519d2e84935ea0a9df62267a02b9f2176ff58301ff3ffc3644bc9a4',
}


def roster(group):
    check(group in (0, 1, 2), 'group')
    if not group:
        for m in HASHES:
            yield 26127204, m
    else:
        for n in (26127304+200*group, 26127404+200*group):
            for m in (*HASHES, 'other', 'othercw', 'cut', 'null', 'nullcw'):
                yield n, m


def veto(x, a, b, mask, words):
    if not (base.target(x) and x.eom and len(x.got) >= 15 and mask.bit_count() >= 2
            and a.attempt and b.attempt and a.eom and b.eom
            and a.end == b.end == x.end == 8*len(x.got)
            and len(a.got) == len(x.got) and a.got == b.got and a.got[:5] == x.got[:5]
            and a.got[5:10] != x.got[5:10] and a.got[10:] == x.got[10:]):
        return False
    for arm in (1, 2):
        if len(words[arm]) < 2:
            return False
        quality, values = words[arm][1]
        if not (quality >= .32 and values == [int.from_bytes(a.got[5:10], 'big')]*3):
            return False
    return True


def assess(n, m, lines):
    x = base.parse(lines[1])
    a, b = [c.alternative(s)[2] for s in lines[2:4]]
    mask = int(lines[0].split()[-1])
    words = [[], [], []]
    for s in lines[4:]:
        arm, q, _, _, *vals = s.split()
        words[int(arm)].append((float(q), list(map(int, vals))))
    flag = veto(x, a, b, mask, words)
    # The original observer checks native traces, input truth and no output override.
    counts, _, _, records = c.audit(n, m, lines)
    truth = bytes.fromhex(lines[0].split()[0])
    if m in HASHES:
        state = base.classify(x, truth)
    elif m.startswith('other'):
        state = 'M' if not x.eom else 'E' if (x.wid, x.il, x.k, x.got, x.end) == (1, 1, 7, truth, 120) else 'W'
    else:
        state = 'control'
    check(not flag or (m in HASHES and state == 'W'), 'false veto')
    check(m not in ('dual', 'other') or state == 'E', 'ordinary positive')
    return state, flag, counts, [v for v in records if v[1] == 1]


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
                  and msg == rows[0].split()[0] and lines[1] == rows[2] == rows[-1], 'stock drift')
        if m in HASHES:
            samples = array('d')
            samples.frombytes((folder/'wave').read_bytes())
            signals.setdefault(n, {})[m] = samples
        state, flag, counts, words = assess(n, m, lines)
        pairs.setdefault(n, {})[m] = (state, flag)
        totals['pairs'] += 1
        totals[('primary_' if m in HASHES else 'other_')+state] += 1
        totals['flags'] += flag
        for col in ('base_ns', 'extra_ns', 'confirmed', 'retries'):
            totals[col] += counts[col]
        totals['rss'] = max(totals['rss'], counts['rss'])
        print(n, m, state, flag, counts['confirmed'], counts['retries'],
              words if state == 'W' else '', flush=True)
    for cases in signals.values():
        superposition(cases)
    check(len(set(payloads.values())) == len(signals) == (2 if group else 1)
          and totals['pairs'] == (18 if group else 4), 'coverage')
    print(group, dict(totals), flush=True)
    if not group:
        p = pairs[26127204]
        check(p['dual'] == p['early'] == ('E', False)
              and p['late'][0] == p['full'][0] == 'W', 'retained states')
        return p['late'][1] and p['full'][1]
    check(totals['extra_ns'] <= totals['base_ns'] and totals['rss'] <= 65536, 'cost')
    return any(p['dual'][0] == 'E' and (p['late'][1] or p['full'][1]) for p in pairs.values())


def collect(out, build, old, group, verify):
    check(group in (0, 1, 2) and not out.is_relative_to(ROOT), 'scope')
    key = pin(build, c.FILES)
    check((build/'pin').read_text() == key, 'observer changed')
    key += ' '+digest(HERE/'cw11.py')
    if not verify:
        out.mkdir(exist_ok=True)
    seen = set()
    for g in range(group+1):
        if not run_group(out, build, old, g, key, verify or g < group, seen):
            print('HOLD: insufficient matched flags')
            return False
    return True


if __name__ == '__main__':
    check(sys.argv[5:] in ([], ['--verify']), 'arguments')
    if not collect(*(Path(p).resolve() for p in sys.argv[1:4]), int(sys.argv[4]), bool(sys.argv[5:])):
        sys.exit(3)
