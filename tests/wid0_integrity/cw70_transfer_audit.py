# SPDX-License-Identifier: GPL-3.0-or-later
"""Check a verified CW70 fresh prefix by trace and archived shadow costs."""
from array import array
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import sys

from cw01_stock import check
from cw61_audit import noise
from cw66_recount import cost, outcome
from cw67_audit import shadow
from cw69_audit import inspect


def ordered(names):
    labels = ('clean cut other null nullcw dual dip4 dip6 partial4 partial6 '
              'third4 third6 combined4 combined6 second4 second6').split()
    seq = [(n+i, label, (d+i+j) % 2) for d, n in enumerate((26146104, 26146204))
           for j, label in enumerate(labels) for i in range(2)]
    seq = seq[:len(names)]
    check(names and names == {f'{n}-{m}' for n, m, _ in seq}, 'prefix')
    return seq


def matched(w, name):
    if name == 'cut':
        check(w[name] == w['clean'][:24192], 'clean cut')
    if name.startswith('combined'):
        check(w[name][:26752] == w['partial'+name[-1]], 'stressed cut')
    if not name.endswith('6'):
        return
    left, right = w[name[:-1]+'4'], w[name]
    check(left[:13952] == right[:13952] and left[19072:] == right[19072:]
          and left != right, 'paired scope')
    for i in range(13952, 19072):
        g = min(96, i-13952, 19071-i)/96
        delta = (w['dual'][i]-w['null'][i])*g*(10**(-.2)-10**(-.3))
        check(abs(left[i]-right[i]-delta) < 1e-12, 'depth')


def recount(root, times):
    names = {p.name for p in root.iterdir()}
    order = ordered(names)
    check({p.name for p in times.iterdir()} == {m+'.json' for m in names}, 'shadow roster')
    seen, pins, waves, messages, results = set(), set(), {}, {}, {}
    counts, ids, shifts, holds, events, cpu = (Counter() for _ in range(6))
    repaired = set()
    for j, (n, name, first) in enumerate(order, 1):
        path = root/f'{n}-{name}'
        raw = (path/'row.json').read_bytes()
        tag, seed, label, arm, h, rows = json.loads(raw)
        data = (path/'wave').read_bytes()
        pins.add(tag)
        check((n, name, first) == (seed, label, arm) and len(pins) == 1 and
              sha256(data).hexdigest() == h and h not in seen, 'identity')
        seen.add(h)
        w = waves.setdefault(n, {})
        w[name] = array('d', data)
        matched(w, name)
        (a, _), (b, logs) = rows
        msg = bytes.fromhex(a[1].split()[0])
        check(a[0].split()[:2] == ['reads', '0'] and b[0].split()[:2] == ['reads', '1']
              and len(msg) == 15-n%2 and b[1].split()[0] == msg.hex()
              and messages.setdefault(n, msg) == msg, 'header')
        if n % 2:
            check(msg == messages[n-1][:14], 'length pair')
        if n == 26146204:
            check(msg[:14] != messages[26146104][:14], 'draw')
        record = json.loads((times/(path.name+'.json')).read_text())
        held, ns = shadow(b, record, tag, sha256(raw).hexdigest())
        mode = name.rstrip('46')
        state = outcome(rows, msg, mode)
        results[n, name] = state
        group = ('noise' if name.startswith('null') else 'positive' if mode in ('clean', 'other')
                 else 'cut' if mode in ('cut', 'partial') else 'signal')
        counts[group, state] += 1
        holds[state[-1]+('M' if held else state[-1])] += 1
        unsafe = state[-1] == 'W' or (held and state[-1] == 'E')
        if group == 'signal':
            t, errors = inspect(a, msg)
            check((t, errors) == inspect(b, msg), 'arm drift')
            events.update(t)
            unsafe |= bool(t['unsafe'] or (t['eligible'] and state[0] == 'E'))
            if state[0] == 'E' and t['matched'] == 2 and errors[0][0] > 0:
                check(not errors[0][-1], 'wrong repair')
                repaired.add(n-n%2)
                events['repairs'] += 1
            if name.endswith('6'):
                shifts[results[n, mode+'4'][0]+state[0]] += 1
            print(n, name, state, errors, t['matched'], 'hold', held)
        else:
            unsafe |= state != ('EEEE' if group == 'positive' else 'MMMM')
        if group == 'noise':
            ids.update(noise(a))
            for idx, lines in enumerate((a, b)):
                ids[f'id{idx}'] += int(lines[2].split()[4])
                ids[f'attempt{idx}'] += int(lines[2].split()[9])
            unsafe |= bool(ids['id1'] or ids['attempt1'])
        check(not unsafe or j == len(names), 'continued after stop')
        trial, peak = cost(rows, False)
        cpu.update(native=int(a[1].split()[1]), trial=trial, score=ns,
                   cw49=sum(map(int, b[1].split()[1:3]))+int(logs[-1].split()[1]))
        cpu['peak'] = max(cpu['peak'], peak)
        if j % 32 == 0 or j == len(order):
            ratio = (cpu['trial']+cpu['score'])/cpu['native']
            print('CPU', n-n%2, (j-1)%32+1, dict(cpu), ratio)
            check(cpu['peak'] <= 65536 and (j % 32 or ratio <= 1.5), 'cost')
            cpu.clear()
    print('verified', len(order), 'of 64', dict(counts))
    print('shadow', dict(holds), '4-to-6 native', dict(shifts))
    print('repair draws', sorted(repaired), 'noise', dict(ids))
    print('events', dict(events))


if __name__ == '__main__':
    recount(Path(sys.argv[1]), Path(sys.argv[2]))
