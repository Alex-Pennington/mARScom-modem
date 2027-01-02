# SPDX-License-Identifier: GPL-3.0-or-later
"""CW65. Recount a verified archive directly from paired receipt fields."""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import sys

from cw01_stock import check
from cw49_audit import classify
from cw60_audit import validate_cut
from cw61_audit import MODES, noise, observe


def windows(lines):
    i, = [j for j, x in enumerate(lines) if x.startswith('observer ')]
    x = lines[2].split()
    active, *end = map(int, lines[i].split()[3:])
    t = Counter(scanned=active, native_end=int(x[10]))
    choices = set()
    for arm, row in enumerate(lines[i+1:i+3], 1):
        v = row.split()
        hits, size = map(int, v[:2])
        check(size == active*(40 if arm == 1 else 20) and 0 <= hits <= size, 'windows')
        check(int(v[9]) == int(active and 2*hits >= size), 'activity')
        t['attempts'] += int(v[9])
        t['completed'] += int(v[10])
        if not int(v[10]):
            continue
        check(active and x[10] == v[9] == '1', 'unmatched activation')
        a, b = (bytes.fromhex(z[17]) for z in (x, v))
        if (x[4:13] == v[4:13] and x[4:11] == '1 0 1 7 17 1 1'.split()
                and int(x[11]) == 8*len(a) == 8*len(b) and len(a) >= 10
                and end[0] == end[arm] and end[3] == end[3+arm] == 0
                and all(left == right or 5 <= j < 10 for j, (left, right) in enumerate(zip(a, b)))):
            t['matched'] += 1
            if a != b:
                choices.add(b)
    t['distinct'] += len(choices)
    return t


def recount(root):
    order = [(n+i, m, (d+i+k) % 2) for d, n in enumerate((26143904, 26144004))
             for k, m in enumerate(MODES) for i in (0, 1)]
    files = {p.name for p in root.iterdir()}
    check(files and files == {f'{n}-{m}' for n, m, _ in order[:len(files)]}, 'prefix')
    pins, seen, messages = set(), set(), {}
    outcomes, costs, checks, counts = (Counter() for _ in range(4))
    for n, m, arm in order[:len(files)]:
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
        if m.startswith('null'):
            checks.update(noise(a))
            for j, line in enumerate((a[2], b[2])):
                checks[f'id{j}'] += int(line.split()[4])
                checks[f'attempt{j}'] += int(line.split()[9])
        if m in ('dual', 'dip', 'third', 'combined'):
            z = windows(a)
            check(z == windows(b), 'window drift')
            flags, detail = observe(a, msg, state)
            counts.update(z)
            counts.update(flags)
            print(n, m, state, dict(z), detail)
        else:
            validate_cut(root, n, m, wave)
            check(state == ('EEEE' if m in ('clean', 'other') else 'MMMM'), 'control')
    print(len(seen), 'pairs', dict(outcomes))
    print('window totals', dict(counts))
    print('noise', dict(checks))
    print('CPU ns and peak KiB', dict(costs))


if __name__ == '__main__':
    recount(Path(sys.argv[1]))
