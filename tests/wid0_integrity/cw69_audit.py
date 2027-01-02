# SPDX-License-Identifier: GPL-3.0-or-later
"""Read a verified CW69 archive without rerunning the receiver or trusting its totals."""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import sys

from cw01_stock import check
from cw61_audit import noise
from cw62_audit import stage
from cw64_audit import marker
from cw65_audit import windows
from cw66_recount import cost, outcome
from cw67_audit import local_counts, transitions

ORDER = ('clean', 'cut', 'other', 'null', 'nullcw', 'dual', 'dip', 'partial',
         'third', 'second', 'combined')


def classify(msg, base, views):
    check(len(base) == len(msg) in (14, 15), 'native length')
    joint = base[5:10] != msg[5:10] and base[10:] != msg[10:]
    pair = len(views) == 2 and all(len(v) == len(msg) for v in views)
    fixed = pair and base[10:] != msg[10:] and all(v[10:] == msg[10:] for v in views)
    copied = joint and fixed and all(v[5:10] == base[5:10] for v in views)
    return Counter(joint=int(joint), complete_third=int(pair), third_fixed=int(fixed),
                   inherited=int(copied), true_repair=int(pair and base != msg and
                                                        all(v == msg for v in views)))


def inspect(lines, msg):
    x = lines[2].split()
    tally = local_counts(lines, msg)
    tally.update(windows(lines))
    recovered = stage(lines, msg)
    if x[10] == '0':
        tally['no_end'] += 1
        return tally, ()
    loc, = [j for j, s in enumerate(lines) if s.startswith('local ')]
    obs, = [j for j, s in enumerate(lines) if s.startswith('observer ')]
    raw = [s.split() for s in lines[loc+3:obs] if s.startswith('0 ') and len(s.split()) == 7]
    words = [int(v[-1]) for v in raw]
    base = bytes.fromhex(x[17])
    check(x[4:11] == '1 0 1 7 17 1 1'.split() and len(words) == int(x[12])
          and marker(words) == int(x[11]) == len(msg)*8
          and b''.join(v.to_bytes(5, 'big') for v in words)[:len(msg)] == base,
          'native bytes or marker')
    active = int(lines[loc].split()[1])
    views = []
    for row in lines[loc+1:loc+3]:
        v = row.split()
        if v[10] == '1':
            check(active == 2, 'inactive view')
            if v[4:12] == x[4:12]:
                views.append(bytes.fromhex(v[17]))
    tally.update(classify(msg, base, views))
    tally['third_trigger'] += int(active == 2)
    check(recovered and recovered[3] == list(map(int, raw[1][-3:])), 'word two')
    # Score only payload bits. At 14 bytes the low byte in word three is marker.
    errors = []
    for j in (1, 2):
        chunk = msg[j*5:j*5+5]
        ref = int.from_bytes(chunk, 'big')
        shift = 8*(5-len(chunk))
        err = tuple(((int(z) >> shift) ^ ref).bit_count() for z in raw[j][-3:])
        check(min(map(int, raw[j][-3:])) >= 0, 'unfinished pass')
        errors.append(err)
        tally['first_bad'+str(j+1)] += int(err[0] != 0)
        tally['last_bad'+str(j+1)] += int(err[-1] != 0)
    return tally, tuple(errors)


def recount(root, draws=(26145504, 26145604)):
    order = [(n+i, m, (d+i+k) % 2) for d, n in enumerate(draws)
             for k, m in enumerate(ORDER) for i in (0, 1)]
    files = {p.name for p in root.iterdir()}
    check(files and files == {f'{n}-{m}' for n, m, _ in order[:len(files)]}, 'prefix')
    pins, seen, payload = set(), set(), {}
    draws_used, counts, pairs, ids, totals, cpu = (Counter() for _ in range(6))
    for j, (n, m, arm) in enumerate(order[:len(files)], 1):
        p = root/f'{n}-{m}'
        tag, seed, mode, first, h, rows = json.loads((p/'row.json').read_text())
        pins.add(tag)
        wave = (p/'wave').read_bytes()
        check((seed, mode, first) == (n, m, arm) and len(pins) == 1 and h not in seen
              and h == sha256(wave).hexdigest(), 'pair identity')
        seen.add(h)
        (a, _), (b, logs) = rows
        msg = bytes.fromhex(a[1].split()[0])
        check(a[0].split()[:2] == ['reads', '0'] and b[0].split()[:2] == ['reads', '1']
              and len(msg) == 15-n%2 and b[1].split()[0] == msg.hex()
              and payload.setdefault(n, msg) == msg, 'headers')
        if n % 2:
            check(payload[n-1][:14] == msg, 'length pairing')
        if m == 'clean' and not n % 2:
            draws_used[msg[:14]] += 1
            check(draws_used[msg[:14]] == 1, 'duplicate draw')
        if m in ('cut', 'combined'):
            short = 'cut' if m == 'cut' else 'partial'
            full = 'clean' if m == 'cut' else 'combined'
            size = 24192 if m == 'cut' else 26752
            check((root/f'{n}-{short}'/'wave').read_bytes() ==
                  (root/f'{n}-{full}'/'wave').read_bytes()[:size*8], 'cut')
        state = outcome(rows, msg, m)
        counts[m, state] += 1
        pairs.update(transitions(state))
        unsafe = state[-1] == 'W' or (state[0] == 'E' and state[-1] != 'E')
        if m.startswith('null'):
            ids.update(noise(a))
            for k, lines in enumerate((a, b)):
                ids[f'id{k}'] += int(lines[2].split()[4])
                ids[f'attempt{k}'] += int(lines[2].split()[9])
            unsafe |= bool(ids['id1'] or ids['attempt1'])
        if m in ('dual', 'dip', 'third', 'second', 'combined'):
            t, errors = inspect(a, msg)
            check((t, errors) == inspect(b, msg), 'trace drift')
            totals.update(t)
            unsafe |= bool(t['unsafe'] or (t['eligible'] and state[0] == 'E'))
            print(n, m, state, errors, 'third trigger', t['third_trigger'],
                  'unsafe second', t['unsafe'])
        check(not unsafe or j == len(files), 'continued after stop')
        full, peak = cost(rows, False)
        cpu.update(native=int(a[1].split()[1]), trial=full,
                   cw49=sum(map(int, b[1].split()[1:3])) + int(logs[-1].split()[1]))
        cpu['peak'] = max(cpu['peak'], peak)
        check(peak <= 65536, 'RSS')
        if j % 22 == 0:
            print('draw', n-1, dict(cpu))
            check(2*cpu['trial'] <= 3*cpu['native'], 'cost')
            cpu.clear()
    if cpu:
        print('partial', dict(cpu))
    print('verified rows', len(seen), 'of', len(order), dict(counts))
    print('transitions', dict(pairs), 'noise', dict(ids))
    print('signals', dict(totals))


if __name__ == '__main__':
    recount(Path(sys.argv[1]))
