# SPDX-License-Identifier: GPL-3.0-or-later
"""Read-only CW59 cross-check after verification. Never decode or change an input."""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import sys

from cw01_stock import check
from cw36 import trace, cw35
from cw45_audit import MARKER
from cw49_audit import classify
from cw56 import compare


def masks(lines, arm, message):
    """XOR the three decisions against each full 40-bit word, including EOM."""
    frame = (message + MARKER).ljust(20, b'\0')
    words = [r.split() for r in lines if r.startswith(f'{arm} ')]
    check(len(message) in (14, 15) and len(words) == 4, 'frame extent')
    out = []
    for j, row in enumerate(words):
        reference = int.from_bytes(frame[5*j:5*j+5], 'big')
        check(len(row) == 7 and all(0 <= int(x) < 1 << 40 for x in row[4:]), 'packed word')
        out.append(tuple(reference ^ int(x) for x in row[4:]))
    return out


def errors(words):
    return [tuple(x.bit_count() for x in word) for word in words]


def inspect(lines, message, n, mode):
    i, = [i for i, s in enumerate(lines) if s.startswith('observer ')]
    if n % 2:
        check(lines[4] == 'prefix 0' and lines[2].split()[10:13] == ['0', '-1', '4']
              and lines[i].split()[3] == '0', 'split end')
        native = masks(lines[11:i], 0, message)
        print(n, mode, 'final word 3 payload / marker bits',
              (native[2][-1] >> 8).bit_count(), (native[2][-1] & 255).bit_count())
        observed = None
    else:
        loc = lines.index('local 2')
        native = masks(lines[6:loc], 0, message)
        active, end, a, b, *limits = map(int, lines[i].split()[3:])
        check(active == 1 and end == a == b and limits == [0]*3, 'observer alignment')
        observed = masks(lines[i+3:], 1, message)
        for arm in (1, 2):
            for j in (loc+arm, i+arm):
                fields = lines[j].split()
                check(fields[4:13] == '1 0 1 7 17 1 1 120 4'.split()
                      and bytes.fromhex(fields[17]) == message, 'view extent or payload')
            third = masks(lines[loc+3:i], arm, message)
            check(third[:2] == native[:2] and not any(map(any, third[2:])), 'local word 3')
            check(masks(lines[i+3:], arm, message) == observed, 'word 2 view disagreement')
        print(n, mode, 'word 2 views, errors by stage', errors(observed))
    print(n, mode, 'native errors by stage', errors(native))
    return native, observed


def audit(root):
    seen, counts, traces = set(), Counter(), {}
    singles = parity = 0
    sources = set()
    modes = ('clean', 'cut', 'other', 'null', 'nullcw', 'dual', 'dip', 'partial', 'third', 'combined')
    cases = {(n, m) for n in (26142604, 26142605, 26142704, 26142705) for m in modes}
    check({p.name for p in root.iterdir()} == {f'{n}-{m}' for n, m in cases}, 'coverage')
    for n, m in sorted(cases):
        p = root/f'{n}-{m}'
        _, seed, mode, first, h, arms = json.loads((p/'row.json').read_text())
        check((seed, mode) == (n, m) and first in (0, 1) and h not in seen
              and h == sha256((p/'wave').read_bytes()).hexdigest(), 'identity')
        seen.add(h)
        (a, _), (b, _) = arms
        msg = bytes.fromhex(a[1].split()[0])
        check(len(msg) == 15-n%2 and msg == bytes.fromhex(b[1].split()[0]), 'paired reference')
        rows = (a[2], a[3], a[6] if a[4].startswith('prefix ') else a[3],
                b[6] if b[4].startswith('prefix ') else b[3])
        state = ''.join(classify(row, msg, m) for row in rows)
        if m in ('third', 'combined', 'dual', 'dip'):
            counts[state] += 1
            if state[0] != 'M':
                check(bytes.fromhex(a[2].split()[17])[5:10] == msg[5:10], 'wrong native word 2')
            if m in ('third', 'combined'):
                if n < 26142704:
                    check(state == ('MMMM' if n % 2 else 'EEEE' if m == 'third' else 'WMMM'),
                          'first draw')
                    traces[n, m] = inspect(a, msg, n, m)
                else:
                    w = a[12].split()
                    check(state == 'MMMM' and a[2].split()[12] == '1' and a[4] == 'prefix 0'
                          and w[0] == '0' and float(w[1]) < .25 and w[3] == '1'
                          and w[4] != w[5], 'weak disagreement')
                    print(n, m, 'weak word 2, quality', w[1])
        elif m in ('null', 'nullcw'):
            check(state == 'MMMM' and all(row.split()[k] == '0' for row in rows
                                          for k in (4, 9, 10)), 'noise')
            check(a[0].split()[2:] == b[0].split()[2:], 'noise header drift')
            for token in a[0].split()[2:]:
                fixed, _, _, ok, _, _, q, raw = trace(token, 0)
                check(not ok and q == -1, 'unexpected support measurement')
                if fixed == 1:
                    singles += 1
                    if any(cw35.parity(x) for x in raw):
                        parity += 1
                        sources.add(n & ~1)
            counts['noise'] += 1
        elif m in ('partial', 'cut'):
            check(state == 'MMMM', 'cut')
            counts['cut'] += 1
        else:
            check(state == 'EEEE', 'positive')
            counts['positive'] += 1
    check(counts == Counter(EEEE=9, WMMM=1, MMMM=6, noise=8, cut=8, positive=8), 'outcomes')
    wrong, filtered = traces[26142604, 'combined']
    exact, twin = traces[26142604, 'third']
    split = traces[26142605, 'combined'][0]
    check(filtered == twin and wrong[2] != exact[2] and filtered[2][0] != 0
          and split[2] == traces[26142605, 'third'][0][2], 'paired stage comparison')
    print('common32 errors at 15 / 14 bytes, shared, differing, marker errors at 14 bytes')
    for left, right in zip(wrong[2], split[2]):
        print(*compare(left, right))
    print('parity / single reads / affected draws', parity, singles, len(sources))
    print(dict(counts))


if __name__ == '__main__':
    audit(Path(sys.argv[1]))
