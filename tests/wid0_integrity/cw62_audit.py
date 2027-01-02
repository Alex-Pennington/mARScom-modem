# SPDX-License-Identifier: GPL-3.0-or-later
"""Post hoc receipt cross-check after CW62 verify. No decoder calls."""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import sys

from cw01_stock import check
from cw49_audit import classify
from cw60_audit import validate_cut
from cw61_audit import MODES, observe, noise


def contrast(before, after, ref):
    """Independently partition the decisions one bit at a time."""
    t = Counter()
    for bit in range(40):
        left, right, truth = [(x >> bit) & 1 for x in (before, after, ref)]
        if left == right:
            t['retained' if left != truth else 'intact'] += 1
        else:
            t['added' if left == truth else 'fixed'] += 1
    return t


def stage(lines, msg):
    """Use the duplicate native record when there was an end."""
    k, = [j for j, s in enumerate(lines) if s.startswith('observer ')]
    loc = next((j for j, s in enumerate(lines) if s.startswith('local ')), None)
    native = [s.split() for s in lines[4 if loc is None else loc+3:k]
              if s.startswith('0 ') and len(s.split()) == 7]
    mark, *fields = lines[-1].split()
    present, entered, fresh, delay, called, *values = map(int, fields)
    check(mark == 'recovery62' and present == (len(native) >= 2), 'native scope')
    if not present:
        check(fields[1:] == '0 0 0 0 -1 -1 -1'.split(), 'no second word')
        return None
    _, quality, alt, weak, *words = native[1]
    check(values == list(map(int, words)), 'copy')
    if values[-1] < 0:
        check(not any((entered, fresh, delay, called)), 'unfinished recovery')
        return None
    q = float(quality)
    check(entered == (.25 <= q < .32 and alt == '1' and weak == '0') and
          0 <= fresh <= entered and called == bool(delay) and called <= entered,
          'boundary')
    a, b, c = values
    check(called or b == c, 'changed without call')
    truth = int.from_bytes(msg[5:10], 'big')
    return q, int(alt), delay, values, contrast(a, b, truth), contrast(b, c, truth)


def audit(root):
    expected = [(base+i, m, (d+k+i) % 2) for d, base in enumerate((26143204, 26143304))
                for k, m in enumerate(MODES) for i in (0, 1)]
    names = {p.name for p in root.iterdir()}
    prefix = expected[:len(names)]
    check(names and names == {f'{n}-{m}' for n, m, _ in prefix}, 'prefix')
    total, rescore, final, cost = Counter(), Counter(), Counter(), Counter()
    seen, pins, known, counted = set(), set(), {}, {}
    for n, m, first in prefix:
        folder = root/f'{n}-{m}'
        key, seed, mode, order, h, rows = json.loads((folder/'row.json').read_text())
        wave = (folder/'wave').read_bytes()
        pins.add(key)
        check((seed, mode, order) == (n, m, first) and h not in seen and len(pins) == 1
              and sha256(wave).hexdigest() == h, 'identity')
        seen.add(h)
        (a, _), (b, logs) = rows
        msg = bytes.fromhex(a[1].split()[0])
        check(len(msg) == 15-n%2 and b[1].split()[0] == msg.hex()
              and known.setdefault(n & ~1, msg[:14]) == msg[:14], 'truth')
        for i, lines in enumerate((a, b)):
            check(lines[0].split()[:2] == ['reads', str(i)], 'arm')
            obs, = [s.split() for s in lines if s.startswith('observer ')]
            cost['peak'] = max(cost['peak'], int(obs[2]))
        cost['native'] += int(a[1].split()[1])
        cost['cw49'] += sum(map(int, b[1].split()[1:3])) + int(logs[-1].split()[1])
        cost['observer'] += int(obs[1])
        labels = [a[2], a[3]] + [x[6] if x[4].startswith('prefix ') else x[3] for x in (a, b)]
        state = ''.join(classify(s, msg, m) for s in labels)
        if m.startswith('null'):
            check(state == 'MMMM', 'noise')
            total.update(noise(a))
            for j in (0, 3):
                total[f'id{j}'] += int(labels[j].split()[4])
                total[f'attempt{j}'] += int(labels[j].split()[9])
            total['noise'] += 1
        elif m in ('clean', 'other'):
            check(state == 'EEEE', 'positive')
            total['positive'] += 1
        elif m in ('cut', 'partial'):
            check(state == 'MMMM', 'cut')
            total['cut'] += 1
            if m == 'partial' and not (root/f'{n}-combined').exists():
                total['missing_partner'] += 1
                if not (root/f'{n}-third').exists():
                    continue
            validate_cut(root, n, m, wave)
        else:
            total[state] += 1
            report = stage(a, msg)
            check(report == stage(b, msg), 'arm drift')
            t, detail = observe(a[:-1], msg, state)
            check((t, detail) == observe(b[:-1], msg, state), 'observer drift')
            total.update(t)
            if report is None:
                check(not detail, 'missing stages')
                continue
            q, alt, delay, values, early, late = report
            total['alt'] += alt
            total['calls'] += int(bool(delay))
            total['changes'] += int(values[1] != values[2])
            rescore.update(early)
            final.update(late)
            if (n-1, m) in counted:
                total['length_pairs'] += 1
                total['equal_passes'] += int(values == counted[n-1, m])
            counted[n, m] = values
            print(n, m, state, q, alt, delay, dict(early), dict(late), detail)
    check(len(set(known.values())) == len(known), 'duplicate draw')
    print('pairs', len(seen), dict(total))
    print('rescore', dict(rescore), 'final', dict(final))
    print('CPU ns and peak KiB', dict(cost))


if __name__ == '__main__':
    audit(Path(sys.argv[1]))
