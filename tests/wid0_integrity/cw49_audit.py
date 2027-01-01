# SPDX-License-Identifier: GPL-3.0-or-later
"""Independent, read-only CW49 comparison. Include a stopping row in the totals."""
from collections import Counter
import hashlib
import json
from pathlib import Path
import sys


def require(ok):
    if not ok:
        raise ValueError('inconsistent CW49 receipt')


def classify(s, msg, mode):
    r = s.split()
    if r[10] == '0':
        require(r[11] == '-1')
        return 'M'
    expected = ('0 3 7 50' if mode in ('lsingle','lnine') else
                '1 1 7 83' if mode in ('other','ssingle','snine') else '0 1 7 17')
    good = (r[2] == '1' and r[4:11] == ('1 '+expected+' 1 1').split()
            and int(r[11]) == 8*len(msg) and bytes.fromhex(r[17]) == msg)
    return 'E' if good else 'W'


def audit(root):
    seen, counts = set(), [Counter(), Counter(), Counter()]
    messages = {}
    for p in sorted(root.iterdir()):
        _, n, m, first, h, arms = json.loads((p/'row.json').read_text())
        samples = (p/'wave').read_bytes()
        require(p.name == f'{n}-{m}' and first in (0, 1) and h not in seen and
                hashlib.sha256(samples).hexdigest() == h)
        seen.add(h)
        g = 0 if n >= 26139604 else 2 if n >= 26139404 else 1
        t = counts[g]
        rows = []
        for i, (lines, records) in enumerate(arms):
            flag, arm, *reads = lines[0].split()
            require(flag == 'reads' and int(arm) == i)
            for token in reads:
                fixed, _, raw, ok, veto, parity, q, *fields = token.split('/')
                support = float(q)
                if support >= 0:
                    require(fixed == ok == '1' and len(fields) >= 1)
                    if m.endswith('single'):
                        require(support >= .35 and veto == '0')
                t['veto'] += int(veto)
            label, cpu, shadow, rss, peak, use, mask = lines[1].split()
            msg = bytes.fromhex(label)
            require(len(msg) == 15-n%2 and messages.setdefault(n, msg) == msg)
            require(int(cpu) > 0 and int(peak) >= int(rss) > 0 and use == '0')
            t['rss'] = max(t['rss'], int(peak))
            if not i:
                t['native_ns'] += int(cpu)
            else:
                t['joint_ns'] += int(cpu)+int(shadow)+int(records[-1].split()[1])
            rows.append([lines[2], lines[3], lines[6] if lines[4].startswith('prefix ') else lines[3]])
        a, b = rows
        if not m.startswith('null'):
            require(a == b)
        states = ''.join(classify(s, msg, m) for s in a+[b[2]])
        t['pairs'] += 1
        if m in ('dual','third','dip','combined'):
            t[states] += 1
            if states != 'EEEE':
                word = a[0].split()
                got = bytes.fromhex(word[17]) if word[17] != '-' else b''
                print(n, m, states, 'blocks', word[12], 'prefix bits wrong',
                      sum((x^y).bit_count() for x,y in zip(got, msg)))
            if states == 'MMEE':
                for lines, _ in arms:
                    require(lines[4] == 'prefix 1' and lines[5].split()[5:] == ['0']*4)
                    t0,a1,b1,y1 = map(int, lines[5].split()[1:5])
                    require(t0+2560 == a1 == b1 == y1)
                    frame = msg+bytes.fromhex('4b65a5b20000')
                    for v in ('1','2'):
                        words = [e.split() for e in lines[11:] if e.startswith(v+' ')]
                        require(len(words) == 4)
                        for j, row in enumerate(words):
                            require(list(map(int, row[-3:])) ==
                                    [int.from_bytes(frame[5*j:5*j+5],'big')]*3)
        elif m.startswith('null'):
            t['noise'] += 1
            for k, r in enumerate((a[0], b[2])):
                t[f'ids{k}'] += int(r.split()[4])
                t[f'attempts{k}'] += int(r.split()[9])
            require(states == 'MMMM')
        elif m.endswith('cut') or m == 'partial':
            t['cuts'] += 1
            require(states == 'MMMM')
            ref, size = ('combined', 26752) if m == 'partial' else (
                ('clean', 24192) if m == 'cut' else (m[0]+'nine', 4444))
            require(samples == (root/f'{n}-{ref}'/'wave').read_bytes()[:8*size])
        else:
            require(states == 'EEEE')
            t['positives'] += 1
    for g, t in enumerate(counts):
        if t:
            print(g, dict(t), 'overhead %', 100*(t['joint_ns']/t['native_ns']-1))


if __name__ == '__main__':
    audit(Path(sys.argv[1]))
