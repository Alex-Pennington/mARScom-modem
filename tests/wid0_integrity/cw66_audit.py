# SPDX-License-Identifier: GPL-3.0-or-later
"""CW66. Recount saved outputs including any safety stop, without calling a receiver."""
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


def independent(lines, msg):
    """Use raw bytes, distinguishing earlier packed words from completed views."""
    x = lines[2].split()
    r = stage(lines, msg)
    t = Counter()
    if r is None:
        return t, ()
    _, _, delay, words, a, b = r
    t.update(calls=int(delay != 0), repaired=b['fixed'], damaged=b['added'],
             rescored_fixed=a['fixed'], rescored_added=a['added'])
    truth = int.from_bytes(msg[5:10], 'big')
    errors = [(value ^ truth).bit_count() for value in words]
    if x[10] == '0':
        t['without_end'] += 1
        return t, errors
    native = bytes.fromhex(x[17])
    check(int(x[11]) == 8*len(native) and len(native) >= 10
          and native[5:10] == words[2].to_bytes(5, 'big'), 'native word or end')
    i, = [j for j, v in enumerate(lines) if v.startswith('observer ')]
    obs = lines[i].split()
    completed = set()
    for k, v in enumerate(lines[i+1:i+3], 1):
        f = v.split()
        if (f[4:13] == x[4:13] and obs[4] == obs[4+k] and obs[7] == obs[7+k] == '0'):
            other = bytes.fromhex(f[17])
            if (other[:5], other[10:]) == (native[:5], native[10:]) and other != native:
                completed.add(int.from_bytes(other[5:10], 'big'))
    early = set(words[:2]) - {words[-1]}
    t['early_only'] += len(early-completed)
    t['local_only'] += len(completed-early)
    t['both_sources'] += len(early & completed)
    if native != msg:
        isolated = (native[:5], native[10:]) == (msg[:5], msg[10:])
        t['isolated'] += int(isolated)
        t['opportunities'] += int(isolated and truth in early | completed)
    return t, errors


def recount(root):
    order = [(n+i, m, (d+i+k) % 2) for d, n in enumerate((26144104, 26144204))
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
            stats, errors = independent(a, msg)
            check((stats, errors) == independent(b, msg), 'guard drift')
            counts.update(stats)
            print(n, m, state, errors, dict(z), detail)
        else:
            validate_cut(root, n, m, wave)
            check(state == ('EEEE' if m in ('clean', 'other') else 'MMMM'), 'control')
    print(len(seen), 'pairs', dict(outcomes))
    print('window totals', dict(counts))
    print('noise', dict(checks))
    print('CPU ns and peak KiB', dict(costs))


if __name__ == '__main__':
    recount(Path(sys.argv[1]))
