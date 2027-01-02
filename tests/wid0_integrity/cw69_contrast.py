# SPDX-License-Identifier: GPL-3.0-or-later
"""Explain the saved dual-dip third-only / joint contrast. No receiver calls."""
from hashlib import sha256
import json
from pathlib import Path
import sys

from cw01_stock import check
from cw18 import evidence
from cw31 import stable
from cw45_audit import check_words
from cw66_recount import outcome


def changes(left, right, start, width):
    """Count hit changes by FFT window center, not FFT support or bin position."""
    new = []
    for old, fresh in zip(left, right, strict=True):
        size, offset, _, a = map(int, old.split())
        n, pos, _, b = map(int, fresh.split())
        check(size == n and pos == offset, 'unpaired window')
        if n == width and a != b:
            check(b == 1 and a == 0 and 13952 <= start+pos < 19072,
                  'lost hit or outside second word')
            new.append(pos)
    return len(new)


def read(root, n, mode):
    p = root/f'{n}-{mode}'
    stamp, seed, m, _, h, rows = json.loads((p/'row.json').read_text())
    wave = (p/'wave').read_bytes()
    check((seed, m) == (n, mode) and sha256(wave).hexdigest() == h, 'identity')
    (a, logs), (b, other) = rows
    msg = bytes.fromhex(a[1].split()[0])
    check(logs[:-1] == other[:-1] and a[2:11] == b[2:11] and
          msg.hex() == b[1].split()[0], 'arms')
    return stamp, msg, wave, a, logs, outcome(rows, msg, m)


def explain(record):
    _, msg, _, a, logs, transition = record
    x = a[2].split()
    check(x[2] == '1' and x[4:13] == '1 0 1 7 17 1 0 -1 2'.split() and
          bytes.fromhex(x[17]) == msg[:10], 'native prefix')
    end = next(i for i, v in enumerate(a) if v.startswith('observer '))
    stages = a[11:end]
    ready = stable(msg[:10], 2, stages)
    check(a[4] == f'prefix {int(ready)}', 'prefix screen')
    mask, run, active, _, views = evidence(logs)
    check(mask.bit_count() >= 2 and run >= 8, 'header or alignment')
    failed = a[13].split()
    check(failed[3] == '1' and min(map(int, failed[4:6])) >= 0
          and failed[4] != failed[5], 'weak third word')
    errors = tuple((int(t)^int.from_bytes(msg[5:10], 'big')).bit_count()
                   for t in a[12].split()[4:])
    if ready:
        prior, left, right, result, *flags = map(int, a[5].split()[1:])
        check(0 <= prior < left == right and not any(flags), 'end alignment')
        for i, count in enumerate((40, 20), 1):
            v = a[6+i].split()
            # Payload-only paths inherit the native acquisition (CW06).
            check(v[:3] == [str(count), str(count), '0'] and v[4:10] == x[4:10]
                  and v[10:13] == ['1', str(len(msg)*8), '4']
                  and bytes.fromhex(v[17]) == msg, 'local completion')
            check_words([tuple(map(int, s.split()[4:])) for s in stages
                         if s.startswith(str(i)+' ')], msg)
        check(result == (left if active else prior), 'reported end')
    else:
        check(len(stages) == 3 and all(v.split()[1] == '0' for v in a[7:9]),
              'unexpected retry')
    expected = ('MEEE' if len(msg) == 15 else 'MMEE') if ready and active else 'MMMM'
    check(transition == expected, 'path attribution')
    return (ready, active, run, errors, tuple(v[0] for v in views))


def contrast(root):
    for n in (26145704, 26145705, 26145804, 26145805):
        third, both, cut = [read(root, n, m) for m in ('third', 'combined', 'partial')]
        check(third[:2] == both[:2] == cut[:2] and cut[2] == both[2][:26752*8]
              and third[2][:13952*8] == both[2][:13952*8]
              and third[2][19072*8:] == both[2][19072*8:]
              and third[2] != both[2], 'matched signals')
        check(cut[-1] == 'MMMM' and all(v.split()[10] == '0' for v in cut[3][7:9]),
              'cut completion')
        left, right = explain(third), explain(both)
        origin = third[3][2].split()[15]
        check(origin == both[3][2].split()[15], 'data origin')
        delta = tuple(changes(third[4][:-2], both[4][:-2], int(float(origin)), w)
                      for w in (256, 512))
        check(delta == tuple(b-a for a, b in zip(left[-1], right[-1]))
              and left[:2] == (True, False) and right[1], 'activity contrast')
        print(n, left, right, 'added hits', delta, third[-1], both[-1], cut[-1])


if __name__ == '__main__':
    contrast(Path(sys.argv[1]))
