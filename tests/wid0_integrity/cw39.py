# SPDX-License-Identifier: GPL-3.0-or-later
"""Prospective matched test of the CW38 veto. No waveform or receiver edits."""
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
import cw29
import cw30
import cw37
import cw38

FILES = tuple(dict.fromkeys(cw38.FILES + cw37.FILES + ('cw39.py',)))
SOURCE = '8e5c45f9516b4503ef09c19e010cd8c287bbae2281b9d255c7c071e2476f4d06'
GROUPS = ((26134504, 26134604), (26134704, 26134804))
PRIMARY = ('dual', 'dip', 'brief', 'briefdip')
EXTENDED = ('third', 'combined')
NOISE = ('null', 'nullcw', 'briefnoise')
SIGNALS = PRIMARY + EXTENDED
CONTROLS = ('clean', 'other', 'cut') + NOISE


def args(mode):
    check(mode in cw30.MODES, 'mode')
    return cw30.SHORT.get(mode, mode), '01' if mode in cw30.SHORT else '10'


def key_for(build):
    check(not build.is_relative_to(ROOT) and digest(build/'main.cpp') == SOURCE and
          (build/'pin').read_text() == pin(build, cw38.FILES), 'CW38 drift')
    return pin(build, FILES)


def capture(folder, build, key, seed, mode):
    with TemporaryDirectory(dir=folder.parent) as tmp:
        stage = Path(tmp)/'row'
        stage.mkdir()
        wave = stage/'wave'
        p = subprocess.run([build/'pair', str(seed), *args(mode), wave], check=True,
                           text=True, capture_output=True, timeout=20)
        row = [key, seed, mode, digest(wave), p.stdout.splitlines(), p.stderr.splitlines()]
        (stage/'row.json').write_text(json.dumps(row))
        os.rename(stage, folder)


def receipt(folder, key, seed, mode, seen, messages):
    stamp, n, label, sha, lines, records = json.loads((folder/'row.json').read_text())
    check((stamp, n, label) == (key, seed, mode) and sha == digest(folder/'wave')
          and sha not in seen, 'identity')
    seen.add(sha)
    truth = bytes.fromhex(lines[0].split()[0])
    check(len(truth) == 15 and messages.setdefault(seed, truth) == truth and
          len(set(messages.values())) == len(messages), 'pairing')
    return sha, lines, records


def delivery(mode, pair):
    check(pair in ('EE', 'MM', 'WM'), 'wrong trial, loss or changed delivery')
    check(mode not in EXTENDED or pair != 'WM', 'extended control intervention')
    return ('primary_' if mode in PRIMARY else 'extended_') + pair


def score(seed, mode, sha, lines, records):
    label, _ = args(mode)
    t = cw29.assess(seed, label, lines, records, sha, False)
    t = Counter({k: v for k, v in t.items() if k.startswith('actual_') or
                 k in ('base_ns', 'scan_ns', 'extra_ns', 'records', 'rss', 'inspected', 'prevented')})
    base, trial = map(cw29.cw08.c.parse, lines[1:3])
    truth = bytes.fromhex(lines[0].split()[0])
    if mode in SIGNALS:
        pair = ''.join(cw29.cw08.c.classify(x, truth) for x in (base, trial))
        check(t['actual_'+pair] == 1, 'native/trial accounting')
        t[delivery(mode, pair)] = 1
        if pair == 'WM':
            check(not trial.got and trial.end == -1 and not trial.eom, 'uncleared delivery')
        print('delivered', pair, flush=True)
    else:
        check(base == trial and not t['inspected'] and not t['prevented'], 'control intervention')
        if mode in NOISE:
            check(not (base.ok or base.attempt or base.eom), 'noise')
        elif mode == 'cut':
            check(not base.eom, 'cut completion')
        else:
            check(base.ok and base.attempt and base.eom and base.wid == int(mode == 'other')
                  and base.il == 1 and base.k == 7 and base.end == 120 and base.got == truth,
                  'positive control')
        t['control_'+mode] = 1
    return t


def matched(rows):
    check(set(rows) == set(cw30.MODES), 'incomplete seed')
    return bool(rows['briefdip']['primary_WM']
                and all(rows[m]['primary_EE'] for m in PRIMARY[:-1])
                and all(rows[m]['extended_EE'] for m in EXTENDED))


def passed(t):
    check(t['records'] == 24 and all(t['control_'+m] == 2 for m in CONTROLS)
          and t['primary_EE'] + t['primary_MM'] + t['primary_WM'] == 8
          and t['extended_EE'] + t['extended_MM'] == 4
          and t['prevented'] == t['primary_WM'], 'denominators')
    check(t['base_ns'] > 0 and 0 <= 2*(t['scan_ns']+t['extra_ns']) <= t['base_ns']
          and 0 < t['rss'] <= 65536, 'cost')
    return 0 < t['matched'] <= t['prevented']


def collect(out, build, group, verify):
    check(group in (0, 1) and not out.is_relative_to(ROOT), 'scope')
    key = key_for(build)
    if not verify:
        out.mkdir(mode=0o700, exist_ok=True)
    seen, messages = set(), {}
    for index in range(group+1):
        t = Counter()
        for seed in GROUPS[index]:
            rows, waves = {}, {}
            for mode in cw30.MODES:
                folder = out/f'{seed}-{mode}'
                if index == group and not verify and not folder.exists():
                    capture(folder, build, key, seed, mode)
                sha, lines, records = receipt(folder, key, seed, mode, seen, messages)
                print(seed, mode, end=' ', flush=True)
                result = rows[mode] = score(seed, mode, sha, lines, records)
                if mode in SIGNALS + NOISE:
                    waves[mode] = array('d', (folder/'wave').read_bytes())
                t['rss'] = max(t['rss'], result['rss'])
                t.update({k: v for k, v in result.items() if k != 'rss' and not k.startswith('actual_')})
            cw37.verify_inputs(waves)
            t['matched'] += int(matched(rows))
        print(index, dict(t), flush=True)
        if not passed(t):
            return False
    return True


if __name__ == '__main__':
    check(len(sys.argv) == 5 and sys.argv[1] in ('run', 'verify'), 'arguments')
    if not collect(Path(sys.argv[2]).resolve(), Path(sys.argv[3]).resolve(), int(sys.argv[4]),
                   sys.argv[1] == 'verify'):
        sys.exit(3)
