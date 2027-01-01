# SPDX-License-Identifier: GPL-3.0-or-later
"""CW50: score the existing CW48 observer on an extended sweep without a dip."""
from array import array
from collections import Counter
import json
from pathlib import Path
import sys

from cw01_stock import ROOT, check
from cw02 import digest, pin
import cw39
import cw40
import cw45
import cw46
import cw48

SELECTED = {
    26139504: ('ecef5d5ef64fb97065a3ee43963896f3de7832abcaf84e7a2777501eeb17c603',
               '3733d2eeba75b4dba54bfcda72b3dd2b927416cb1afe38e2b80e3feb96b42876'),
    26139505: ('8fa1f8ddb4ba109d8daa48660ec82c1add13503dd072bb4850c02881d39bec15',
               '2d7b6852ff5848f52e510ffae51f4119f3d5b7776cc3f70ea7e68f42b8b9d7b7'),
}
BASES = (26140604, 26140704)
FILES = cw48.FILES + ('cw50.py',)


def observed(n, mode, raw, logs, msg):
    hit = any(s.startswith('observe ') for s in raw)
    if hit:
        check(n % 2 == 1 and mode in ('third', 'combined') and
              raw[6].startswith('observe '), 'unexpected activation')
        raw = cw48.observe(raw, logs, msg)
        check(not any(s.startswith('observe ') for s in raw), 'duplicate observer')
    return hit, raw


def budget(t):
    check(0 < t['rss'] <= 65536 and t['base_ns'] > 0 and
          0 <= 2*(t['scan_ns']+t['extra_ns']) <= t['base_ns'], 'resource hold')


def collect(out, build, verify):
    check(not out.is_relative_to(ROOT) and not build.is_relative_to(ROOT), 'external directories')
    check((build/'pin').read_text() == pin(build, cw48.FILES) and
          digest(build/'main.cpp') == 'd1d31a9c6292d2b0bd2d1be5cfade3fbd15a84f195139cf8d8d9fc7c56f9c01e',
          'CW48 drift')
    key = pin(build, FILES)
    if not verify:
        out.mkdir(mode=0o700, exist_ok=True)
    selected = [(n, 'third') for n in SELECTED]
    fresh = [(b+i, m) for b in BASES for i in (0, 1) for m in cw46.MODES]
    check({f.name for f in out.iterdir()} <= {f'{n}-{m}' for n,m in selected+fresh}, 'scope')
    seen, messages = set(), {}
    for group, roster in enumerate((selected, fresh)):
        t, waves = Counter(), {}
        for n, m in roster:
            folder = out/f'{n}-{m}'
            if not verify and not folder.exists():
                if m == 'partial':
                    cw46.capture_partial(folder, build, key, n)
                else:
                    cw39.capture(folder, build, key, n, m)
            stamp, index, label, h, raw, logs = json.loads((folder/'row.json').read_text())
            check((stamp,index,label) == (key,n,m) and h == digest(folder/'wave')
                  and h not in seen, 'identity')
            seen.add(h)
            msg = bytes.fromhex(raw[0].split()[0])
            check(len(msg) == 15-n%2 and messages.setdefault(n, msg) == msg, 'message')
            print(n, m, flush=True)
            hit, raw = observed(n, m, raw, logs, msg)
            pair, gain, counts = cw46.score(n, m, h, raw, logs)
            check(not hit or (pair == 'MM' and not gain), 'changed output')
            if hit:
                print('shadow only', raw[4], flush=True)
                t['shadow_'+m] += 1
            if not group:
                lines = raw[:4]+raw[6:] if raw[3].startswith('prefix ') else raw
                check((h, cw40.signature(lines, logs)) == SELECTED[n], 'selected drift')
                check((hit, pair) == ((True,'MM') if n%2 else (False,'EE')), 'selected contrast')
            else:
                samples = array('d', (folder/'wave').read_bytes())
                w = waves.setdefault(n, {})
                if m == 'partial':
                    check(samples == w['combined'][:26752], 'stressed cut')
                elif m == 'cut':
                    check(samples == w['clean'][:24192], 'clean cut')
                elif m != 'other':
                    w[m] = samples
            if m in cw45.SIGNALS:
                t['ME' if gain else pair] += 1
                t['split'] += int(gain)
            t['rss'] = max(t['rss'], counts['rss'])
            for k in ('base_ns','extra_ns','scan_ns','records','prevented'):
                t[k] += counts[k]
        check(t['records'] == len(roster), 'coverage')
        budget(t)
        if group:
            for w in waves.values():
                del w['clean']
                cw45.verify_samples(w)
            for n in BASES:
                cw45.common(waves[n]['null'], waves[n+1]['null'], messages[n], messages[n+1])
        else:
            check(messages[26139504][:-1] == messages[26139505], 'selected pairing')
        print('group', group, dict(t), flush=True)
    check(len(seen) == 42 and len({msg[:14] for msg in messages.values()}) == 3, 'independence')
    return t['shadow_third'] > 0


if __name__ == '__main__':
    check(len(sys.argv) == 4 and sys.argv[1] in ('run', 'verify'), 'usage')
    if not collect(Path(sys.argv[2]).resolve(), Path(sys.argv[3]).resolve(), sys.argv[1] == 'verify'):
        sys.exit(3)
