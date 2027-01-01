# SPDX-License-Identifier: GPL-3.0-or-later
"""Explain the CW42 group-zero stop from saved evidence. Never advance a group."""
from array import array
from pathlib import Path
import sys

from cw42 import FILES, GROUPS, MILD, MODES, check, cw39, cw40, pin, verify_samples


def prefix_changes(lines):
    truth = lines[0].split()[0]
    raw = lines[1].split()
    check(lines[1] == lines[2] and lines[3] == 'prefix 0' and len(lines) == 11
          and raw[4:13] == '1 0 1 7 17 1 0 -1 2'.split()
          and raw[17] == truth[:20], 'native prefix')
    changes = []
    for i, word in enumerate(lines[8:10]):
        fields = word.split()
        first, second, last = map(int, fields[-3:])
        check(fields[0] == '0' and 0 <= first < 2**40 and
              second == last == int(truth[10*i:10*i+10], 16), 'rescored prefix')
        changes.append((first ^ last).bit_count())
    check(any(changes), 'no prior change')
    return changes


def wid1_stop(lines, records):
    x = lines[1].split()
    check(lines[1] == lines[2] and lines[3] == 'prefix 0' and len(lines) == 8
          and x[2] == '1' and x[4:15] == '1 1 1 7 83 1 0 -1 0 3 1'.split()
          and x[16:] == ['nine-fixed', '-'] and lines[0].split()[-2:] == ['0', '0']
          and records[-2] == 'activity 0 0 0 0 0', 'unexpected control')
    return int(x[3]), float(x[15])


def diagnose(out, build):
    key = pin(build, FILES)
    check((build/'pin').read_text() == key, 'build')
    a, b = GROUPS[0]
    cases = [(a, m) for m in MODES] + [(b, 'clean'), (b, 'other')]
    check({p.name for p in out.iterdir()} == {f'{n}-{m}' for n, m in cases}, 'stop roster')
    seen, messages, waves = set(), {}, {}
    for n, m in cases:
        folder = out/f'{n}-{m}'
        h, lines, records = cw39.receipt(folder, key, n, m, seen, messages)
        if (n, m) == (b, 'other'):
            sample, data = wid1_stop(lines, records)
            try:
                cw40.score(n, m, h, lines, records, False)
            except ValueError as exc:
                check(str(exc) == 'positive control', 'different stop')
                print(f'STOP WID 1 miss, acquisition {sample}, data {data:.6f}')
                return
            raise ValueError('expected mandatory stop')
        pair, _ = cw40.score(n, MILD.get(m, m), h, lines, records, False)
        check(lines[1] == lines[2], 'arm change')
        if m in ('third', 'both7', 'combined'):
            check(pair == 'MM', 'sweep outcome')
            print(m, 'changed bits in accepted prefix words', prefix_changes(lines))
        elif m in ('dual', 'dip7', 'dip'):
            check(pair == 'EE', 'twin')
        if n == a and m not in ('clean', 'other', 'cut'):
            waves[m] = array('d', (folder/'wave').read_bytes())
        if m == 'combined':
            verify_samples(waves)


if __name__ == '__main__':
    diagnose(*(Path(arg).resolve() for arg in sys.argv[1:]))
