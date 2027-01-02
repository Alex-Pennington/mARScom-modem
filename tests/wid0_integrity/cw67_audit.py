# SPDX-License-Identifier: GPL-3.0-or-later
"""CW67. Independently recount the verified prefix, including the stopping row."""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import sys

from cw01_stock import check
from cw49_audit import classify
from cw60_audit import blind, validate_cut
from cw61_audit import MODES, noise, observe
from cw66_audit import independent
from cw65_audit import windows



def transitions(state):
    base = state[0]
    return Counter({(j, base, other): 1 for j, other in enumerate(state[1:], 1)})


def local_counts(lines, expected):
    index, = [i for i, s in enumerate(lines) if s.startswith('observer ')]
    views = [v.split() for v in lines[index+1:index+3]]
    deliveries = [bytes.fromhex(r[17]) for r in views if r[10] == '1']
    eligible = blind(lines[:-1])
    truth = deliveries == [expected, expected]
    return Counter(unsafe=sum(v != expected for v in deliveries),
                   eligible=int(eligible), local_exact=int(truth),
                   exact_alternative=int(eligible and truth and
                                         bytes.fromhex(lines[2].split()[17]) != expected))


def recount(root):
    order = [(n+i, m, (d+i+k) % 2) for d, n in enumerate((26144504, 26144604))
             for k, m in enumerate(MODES) for i in (0, 1)]
    files = {p.name for p in root.iterdir()}
    check(files and files == {f'{n}-{m}' for n, m, _ in order[:len(files)]}, 'prefix')
    pins, seen, messages = set(), set(), {}
    outcomes, costs, checks, counts = (Counter() for _ in range(4))
    paired = Counter()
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
        if m.startswith('null'):
            checks.update(noise(a))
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
            print(n, m, state, errors, dict(z), detail)
        else:
            validate_cut(root, n, m, wave)
            check(state == ('EEEE' if m in ('clean', 'other') else 'MMMM'), 'control')
    print(len(seen), 'pairs', dict(outcomes))
    print('window totals', dict(counts))
    print('paired vs native', dict(paired))
    print('noise', dict(checks))
    print('CPU ns and peak KiB', dict(costs))


    check(not counts['unsafe'] and not counts['false_flag'] and
          counts['eligible'] == counts['exact_alternative'] == counts['flag'],
          'unsafe views or false flag')
    print('coverage', 'complete' if len(files) == 40 else 'prefix only')


if __name__ == '__main__':
    recount(Path(sys.argv[1]))
