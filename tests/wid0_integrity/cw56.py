# SPDX-License-Identifier: GPL-3.0-or-later
"""CW56: compare a withheld native end with its missing split-marker twin."""
from array import array
from collections import Counter
import json
from pathlib import Path
import sys

from cw01_stock import ROOT, check
from cw02 import digest, pin
import cw39
import cw45
import cw46
import cw48

import cw50
import cw45_audit as audit

REPORTED = {26140004:19, 26140005:18, 26140304:24, 26140305:17}
BASES = (26141804,26141904)
FILES = cw50.FILES + ('cw56.py',)


def compare(a, b):
    # Only the first 32 bits of word three are payload in both lengths.
    left, right = a >> 8, b >> 8
    return (left.bit_count(),right.bit_count(),(left & right).bit_count(),
            (left ^ right).bit_count(),(b & 255).bit_count())


def damage(words, msg):
    check(len(msg) in (14,15) and len(words) == 4,'extent')
    ref = (msg+audit.MARKER).ljust(20,b'\0')
    masks = []
    for j,word in enumerate(words):
        check(len(word)==3 and all(0 <= k < 2**40 for k in word),'word')
        v = int.from_bytes(ref[j*5:j*5+5],'big')
        masks.append(tuple(k^v for k in word))
    print('native errors',[[v.bit_count() for v in w] for w in masks],flush=True)
    check(all(not any(masks[j]) for j in (0,1,3)), 'other word damaged')
    check(masks[2][-1] and (len(msg)==15 or masks[2][-1]&255), 'no marker damage')
    return masks[2][-1]


def stages(rows, arm):
    return [tuple(map(int,r.split()[4:])) for r in rows if r.startswith(str(arm)+' ')]


def contrast(msg, pair, hit, raw):
    if len(msg)==15:
        if pair != 'WM':
            return None
        check(not hit and raw[1].split()[10:13] == ['1','120','4'] and
              raw[2].split()[17]=='-' and raw.count('local 2')==1, 'withdrawal')
        i = raw.index('local 2')
        native = raw[5:i]
        for arm in (1,2):
            v = raw[i+arm].split()
            hits,total = map(int,v[:2])
            check(total==40>>(arm-1) and total>=hits>=total//2 and
                  v[4:13]=='1 0 1 7 17 1 1 120 4'.split() and bytes.fromhex(v[17])==msg,
                  'local alignment')
            audit.check_words(stages(raw[i+3:],arm),msg)
    else:
        if not hit:
            return None
        check(pair=='MM','unexpected split result')
        native = raw[10:]
    return damage(stages(native,0),msg)


def collect(out, build, verify):
    check(not out.is_relative_to(ROOT) and not build.is_relative_to(ROOT), 'external directories')
    check((build/'pin').read_text() == pin(build, cw48.FILES) and
          digest(build/'main.cpp') == 'd1d31a9c6292d2b0bd2d1be5cfade3fbd15a84f195139cf8d8d9fc7c56f9c01e',
          'CW48 drift')
    key = pin(build, FILES)
    if not verify:
        out.mkdir(mode=0o700, exist_ok=True)
    selected = [(n, 'combined') for n in REPORTED]
    fresh = [(b+i, m) for b in BASES for i in (0, 1) for m in cw46.MODES]
    check({f.name for f in out.iterdir()} <= {f'{n}-{m}' for n,m in selected+fresh}, 'scope')
    seen, messages = set(), {}
    for group, roster in enumerate((selected, fresh)):
        t, waves, masks = Counter(), {}, {}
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
            hit, raw = cw50.observed(n, m, raw, logs, msg)
            pair, gain, counts = cw46.score(n, m, h, raw, logs)
            check(not hit or (m=='combined' and pair=='MM' and not gain), 'scope')
            if m=='combined':
                mask = contrast(msg,pair,hit,raw)
                if mask is not None:
                    masks[n] = mask
                if not group:
                    check(mask is not None and mask.bit_count()==REPORTED[n],'report contrast')
                print('observed',hit,'withheld',pair=='WM',flush=True)
            if group:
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
        cw50.budget(t)
        if group:
            for w in waves.values():
                del w['clean']
                cw45.verify_samples(w)
            for n in BASES:
                cw45.common(waves[n]['null'], waves[n+1]['null'], messages[n], messages[n+1])
        matches = 0
        for n in (BASES if group else (26140004,26140304)):
            check(messages[n][:-1]==messages[n+1], 'length pairing')
            if n in masks and n+1 in masks:
                result = compare(masks[n],masks[n+1])
                print('draw', n, 'shared payload errors, overlap, disagreement, marker', result)
                matches += 1
        print('group',group,dict(t),'contrasts',matches,flush=True)
        check(group or matches==2, 'selected')
    check(len(seen)==44 and len({msg[:14] for msg in messages.values()})==4,'coverage')
    return bool(matches)


if __name__ == '__main__':
    check(len(sys.argv) == 4 and sys.argv[1] in ('run', 'verify'), 'usage')
    if not collect(Path(sys.argv[2]).resolve(), Path(sys.argv[3]).resolve(), sys.argv[1] == 'verify'):
        sys.exit(3)
