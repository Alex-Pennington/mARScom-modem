# SPDX-License-Identifier: GPL-3.0-or-later
"""Count the reached CW46 observations, including the row that stopped the run."""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import sys

from cw45_audit import require, state, inspect_combined, MARKER


def audit(root):
    modes = 'dual dip third combined clean other cut null nullcw partial'.split()
    selected = [(s+i, 'combined') for s in (26138204, 26138304) for i in range(2)]
    fresh = [(s+i, m) for s in (26138404, 26138504) for m in modes for i in range(2)]
    stop = (26138504, 'null')
    reached = fresh[:fresh.index(stop)+1]
    require({f.name for f in root.iterdir()} == {f'{n}-{m}' for n, m in selected+reached}, 'roster')
    seen = set()
    for group in (selected, reached):
        totals = Counter()
        for n, m in group:
            folder = root/f'{n}-{m}'
            _, ident, mode, h, raw, records = json.loads((folder/'row.json').read_text())
            wave = (folder/'wave').read_bytes()
            require((ident, mode) == (n, m) and sha256(wave).hexdigest() == h and h not in seen, 'identity')
            seen.add(h)
            msg, cpu, shadow, base, peak, used, mask = raw[0].split()
            truth = bytes.fromhex(msg)
            require(len(truth) == 15-n%2 and used == '0', 'length or shadow')
            prefix = raw[3].startswith('prefix ')
            rows = [raw[1], raw[2], raw[5] if prefix else raw[2]]
            x, y, z = [r.split() for r in rows]
            triple = ''.join(state(r, truth, int(m == 'other')) for r in (x, y, z))
            totals['native_ns'] += int(cpu)
            totals['extra_ns'] += int(shadow)+int(records[-1].split()[1])
            totals['peak_KiB'] = max(totals['peak_KiB'], int(peak))
            if m in modes[:4]:
                totals[triple] += 1
                if triple == 'MME':
                    inspect_combined(raw[:4]+raw[6:], records, truth)
                    a, b, c, d, *flags = map(int, raw[4].split()[1:])
                    require(b == c == d == a+2560 and flags == [0]*4, 'symbol ends')
                else:
                    require(y == z and triple in ('EEE', 'MEE', 'WMM', 'MMM'), 'change')
                if m == 'combined':
                    expect = (truth+MARKER).ljust(20, b'\0')
                    got = bytes.fromhex(x[17])
                    print(n, triple, 'bits different in available bytes',
                          sum((s^t).bit_count() for s, t in zip(got, expect)), 'bytes', len(got))
            elif m in ('clean', 'other'):
                require(x == y == z and triple == 'EEE', 'positive')
                totals['positive'] += 1
            else:
                require(x == y == z and triple == 'MMM', 'negative')
                totals[m] += 1
                if m.startswith('null'):
                    require((x[4], x[9]) == (('1','1') if (n,m) == stop else ('0','0')), 'noise')
                    if (n,m) == stop:
                        require(x[5:9] == ['0','3','7','50'] and x[12:15] == ['0','1','1']
                                and x[17] == '-' and float(x[15]) > len(wave)//8, 'empty attempt')
                        print('noise', n, x[8], x[15], len(wave)//8, h)
                else:
                    ref = 'clean' if m == 'cut' else 'combined'
                    length = 24192 if m == 'cut' else 26752
                    original = (root/f'{n}-{ref}'/'wave').read_bytes()
                    require(wave == original[:8*length], 'cut')
        print(len(group), dict(totals), 100*totals['extra_ns']/totals['native_ns'])


if __name__ == '__main__':
    audit(Path(sys.argv[1]))
