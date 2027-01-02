# SPDX-License-Identifier: GPL-3.0-or-later
"""Post hoc checks on the two CW58 local draws. No decoding or case generation."""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import sys

from cw01_stock import check
from cw45_audit import check_words
from cw49_audit import classify
import cw56
import cw57
import cw58


def overlap(second, third, both, observed):
    """All possible damaged-word allocations among the reported correct views."""
    check(min(second, third, both, observed) >= 0 and observed <= second+third+both,
          'inconsistent margins')
    return [(s, observed-s-b, b) for s in range(second+1) for b in range(both+1)
            if 0 <= observed-s-b <= third]


def bounds():
    # #113 detailed report. Conditional on the reported views being the
    # two conflict inputs, not global shadows or post-hoc alternative decodes.
    tables = overlap(21, 10, 1, 17)
    print('reported margins only',
          'minimum outside', min(s+b for s, t, b in tables),
          'minimum second only', min(s for s, t, b in tables),
          'maximum both', max(b for s, t, b in tables))


def mechanism(n, raw, logs, msg):
    if n % 2:
        check(len(raw) == 14 and raw[3] == 'prefix 0' and
              raw[1].split()[10:13] == ['0', '-1', '4'], 'miss path')
        return cw56.damage(cw56.stages(raw[10:], 0), msg)
    mask = cw56.contrast(msg, 'WM', False, raw)
    check(len(raw) == 32 and raw[17] == 'local 2', 'trace extent')
    for i in (1, 2):
        check_words(cw56.stages(raw[5:17], i), msg)
        global_view = raw[2+i].split()
        check(global_view[10:12] == ['1', '120'] and bytes.fromhex(global_view[17]) == msg,
              'global end')
    check(cw57.corroborate(raw[1:], logs) is None, 'unexpected rescore match')
    print(n, 'quality', raw[7].split()[1])
    return mask


def audit(root):
    """Run only after cw58.py verify local. Check the recorded result, not a new gate."""
    seeds = cw58.SETS['local']
    counts, masks, hashes = Counter(), {}, set()
    for _, n, m, first in cw58.roster(seeds):
        p = root/f'{n}-{m}'
        _, i, mode, order, h, arms = json.loads((p/'row.json').read_text())
        check((i, mode, order) == (n, m, first) and len(arms) == 2 and h not in hashes and
              sha256((p/'wave').read_bytes()).hexdigest() == h, 'input identity')
        hashes.add(h)
        (a, logs), (b, _) = arms
        msg = bytes.fromhex(a[1].split()[0])
        check(msg == bytes.fromhex(b[1].split()[0]), 'truth drift')
        rows = [a[2], a[3], a[6] if a[4].startswith('prefix ') else a[3],
                b[6] if b[4].startswith('prefix ') else b[3]]
        states = ''.join(classify(row, msg, m) for row in rows)
        if m in ('dual', 'dip', 'third', 'combined'):
            counts[states] += 1
            if m == 'combined':
                check(states == ('MMMM' if n % 2 else 'WMMM'), 'combined transition')
                masks[n] = mechanism(n, a[1:], logs, msg)
        elif m in ('null', 'nullcw'):
            check(states == 'MMMM' and all(all(x.split()[j] == '0' for j in (4, 9, 10))
                                          for x in rows), 'noise')
            counts['noise'] += 1
        elif m.endswith('cut') or m == 'partial':
            check(states == 'MMMM', 'cut')
            counts['cut'] += 1
        else:
            check(states == 'EEEE', 'positive')
            counts['positive'] += 1
    check(counts == Counter(EEEE=12, WMMM=2, MMMM=2, positive=16, cut=12, noise=12)
          and len(hashes) == 56, 'unexpected local result')
    for n in seeds[:2]:
        print(n, 'common15 common14 shared different marker14', *cw56.compare(masks[n], masks[n+1]))
    print(dict(counts))


if __name__ == '__main__':
    bounds()
    audit(Path(sys.argv[1]))
