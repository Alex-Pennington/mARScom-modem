# SPDX-License-Identifier: GPL-3.0-or-later
"""Recount verified CW68 receipts via the duplicate native trace. No receiver calls."""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import sys

from cw01_stock import check
from cw49_audit import classify
from cw60_audit import validate_cut
from cw61_audit import MODES, noise, observe
from cw62_audit import stage
from cw65_audit import windows
from cw66_audit import independent
from cw67_audit import local_counts, shadow, transitions


def confirm(lines, msg, flags, z):
    """Check native marker and both views directly against the received fields."""
    loc, = [i for i, v in enumerate(lines) if v.startswith('local ')]
    obs, = [i for i, v in enumerate(lines) if v.startswith('observer ')]
    words = [int(v.split()[-1]) for v in lines[loc+3:obs]
             if v.startswith('0 ') and len(v.split()) == 7]
    bits = ''.join(format(v, '040b') for v in words)
    expected = ''.join(format(b, '08b') for b in msg)
    x = lines[2].split()
    check(bits.startswith(expected) and bits.find(format(0x4b65a5b2, '032b')) ==
          len(expected) == int(x[11]) and int(x[12]) == len(words), 'native end')
    a, b, final = stage(lines, msg)[3]
    check(final == int.from_bytes(msg[5:10], 'big') and
          flags['exact_competing'] == (a != b), 'duplicate trace')
    ok = flags['aligned'] and a != final
    if ok and z['matched'] == 2:
        for v in lines[obs+1:obs+3]:
            check(v.split()[4:13] == x[4:13] and bytes.fromhex(v.split()[17]) == msg,
                  'false repair')
        return True
    return False


def recount(root, times, shallow=False):
    bases = (26145104, 26145204) if shallow else (26144904, 26145004)
    repairs = Counter()
    draws = set()
    draw = Counter()
    order = [(n+i, m, (d+i+k) % 2) for d, n in enumerate(bases)
             for k, m in enumerate(MODES)
             for i in ((1, 0) if m == 'combined' else (0, 1))]
    files = {p.name for p in root.iterdir()}
    check(files and files == {f'{n}-{m}' for n, m, _ in order[:len(files)]}, 'prefix')
    pins, seen, messages = set(), set(), {}
    outcomes, costs, checks, counts = (Counter() for _ in range(4))
    paired, hypothetical = Counter(), Counter()
    check({f.name for f in times.iterdir()} == {s+'.json' for s in files}, 'cost roster')
    for index, (n, m, arm) in enumerate(order[:len(files)]):
        p = root/f'{n}-{m}'
        tag, seed, label, first, h, rows = json.loads((p/'row.json').read_text())
        wave = (p/'wave').read_bytes()
        pins.add(tag)
        check((seed, label, first) == (n, m, arm) and sha256(wave).hexdigest() == h
              and h not in seen and len(pins) == 1, 'receipt')
        seen.add(h)
        (a, _), (b, logs) = rows
        msg = bytes.fromhex(a[1].split()[0])
        check(len(msg) == 15-n%2 and messages.setdefault(n, msg) == msg
              and msg.hex() == b[1].split()[0], 'truth')
        if n % 2:
            check(messages[n-1][:14] == msg, 'length partner')
        for j, lines in enumerate((a, b)):
            check(lines[0].split()[:2] == ['reads', str(j)], 'arm')
            obs, = [s.split() for s in lines if s.startswith('observer ')]
            costs['peak'] = max(costs['peak'], int(obs[2]))
        costs['native'] += int(a[1].split()[1])
        costs['cw49'] += sum(map(int, b[1].split()[1:3])) + int(logs[-1].split()[1])
        costs['observer'] += int(obs[1])
        labels = [a[2], a[3]]+[v[6] if v[4].startswith('prefix ') else v[3] for v in (a, b)]
        state = ''.join(classify(z, msg, m) for z in labels)
        outcomes[m, state] += 1
        check('W' not in state or index+1 == len(files), 'past safety stop')
        paired.update(transitions(state))
        record = json.loads((times/(p.name+'.json')).read_text())
        held, cpu = shadow(b, record, tag, sha256((p/'row.json').read_bytes()).hexdigest())
        check(not held or state[-1] != 'M', 'held no delivery')
        hypothetical[state[-1]+('M' if held else state[-1])] += 1
        costs['conditional'] += cpu
        draw['native'] += int(a[1].split()[1])
        draw['trial'] += (sum(map(int, b[1].split()[1:3])) + int(logs[-1].split()[1])
                          + int(obs[1]) + cpu)
        check(costs['peak'] <= 65536 and not (state[-1] == 'E' and held), 'limits')
        if (index+1) % 20 == 0:
            print('draw cost', n-n%2, dict(draw))
            check(2*draw['trial'] <= 3*draw['native'], 'CPU')
            draw.clear()
        if m.startswith('null'):
            checks.update(noise(a))
            if noise(a)['count_parity']:
                print('parity', n, m, dict(noise(a)))
            for j, line in enumerate((a[2], b[2])):
                checks[f'id{j}'] += int(line.split()[4])
                checks[f'attempt{j}'] += int(line.split()[9])
        if m in ('dual', 'dip', 'third', 'combined'):
            z = windows(a)
            check(z == windows(b), 'window drift')
            flags, detail = observe(a, msg, state)
            locals_a = local_counts(a, msg)
            check(locals_a == local_counts(b, msg), 'local results')
            counts.update(locals_a)
            counts.update(z)
            counts.update(flags)
            stats, errors = independent(a, msg)
            check((stats, errors) == independent(b, msg), 'guard drift')
            counts.update(stats)
            if state[0] == 'E':
                yes = confirm(a, msg, flags, z)
                check(yes == confirm(b, msg, flags, z), 'repair drift')
                if yes:
                    repairs[n, m, len(msg)] += 1
                    draws.add(n-n%2)
            print(n, m, state, errors, dict(z), detail)
        else:
            validate_cut(root, n, m, wave)
            check(state == ('EEEE' if m in ('clean', 'other') else 'MMMM'), 'control')
    print('matched repairs', sum(repairs.values()), 'draws', len(draws), dict(repairs))
    print(len(seen), 'pairs', dict(outcomes))
    print('window totals', dict(counts))
    print('paired vs native', dict(paired))
    print('hypothetical vs CW49', dict(hypothetical))
    print('noise', dict(checks))
    print('CPU ns and peak KiB', dict(costs))
    check(not counts['unsafe'] and not counts['false_flag'] and
          counts['eligible'] == counts['exact_alternative'] == counts['flag'],
          'unsafe views or false flag')
    print('coverage', 'complete' if len(files) == 40 else 'prefix only')


if __name__ == '__main__':
    check(len(sys.argv) == 3 or (len(sys.argv) == 4 and sys.argv[3] == 'shallow'), 'usage')
    recount(*map(Path, sys.argv[1:3]), shallow=len(sys.argv) == 4)
