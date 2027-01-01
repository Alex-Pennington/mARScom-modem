# SPDX-License-Identifier: GPL-3.0-or-later
"""Count CW48 deliveries and observations independently of the run scorer."""
from collections import Counter
import hashlib
import json
from pathlib import Path
import sys


def require(ok):
    if not ok:
        raise ValueError('inconsistent CW48 receipt')


def inspect(root):
    modes = 'dual dip third combined clean other cut null nullcw partial'.split()
    roster = [(26138505, 'combined')]+[(n, m) for n in (26139005, 26139105) for m in modes]
    require({p.name for p in root.iterdir()} == {f'{n}-{m}' for n, m in roster})
    seen, totals = set(), Counter()
    for n, m in roster:
        p = root/f'{n}-{m}'
        _, index, mode, h, lines, logs = json.loads((p/'row.json').read_text())
        require((index, mode) == (n, m) and h not in seen and
                h == hashlib.sha256((p/'wave').read_bytes()).hexdigest())
        seen.add(h)
        msg, cpu, extra, _, peak, used, mask = lines[0].split()
        require(len(bytes.fromhex(msg)) == 14 and used == '0')
        stock, base = lines[1:3]
        trial = lines[5] if lines[3].startswith('prefix ') else base
        observe = [s for s in lines if s.startswith('observe ')]
        require(bool(observe) == (n == 26138505))

        def check_output(s, end):
            x = s.split()
            if end:
                require(x[4:12] == ['1', str(int(m == 'other')), '1', '7',
                                     '83' if m == 'other' else '17', '1', '1', '112']
                        and x[-1] == msg)
            else:
                require(x[10:12] == ['0', '-1'])
                if m.startswith('null'):
                    require(x[4] == x[9] == '0')

        if n == 26138505:
            require(stock == base == trial and observe == ['observe 6848 6848 0 0 8'])
            check_output(stock, False)
            data = bytes.fromhex(stock.split()[-1])
            frame = bytes.fromhex(msg+'4b65a5b20000')
            require(len(data) == 20 and data[:10] == frame[:10] and data[15:] == frame[15:])
            print('selected payload and marker bit errors',
                  sum((x^y).bit_count() for x, y in zip(data[:14], frame[:14])),
                  (data[14]^frame[14]).bit_count())
        else:
            ok = m in ('clean', 'dual', 'dip', 'third', 'other')
            require(stock == base and (trial == stock) == (m != 'combined'))
            check_output(stock, ok)
            check_output(trial, ok or m == 'combined')
            totals['added'] += int(trial != base)
            totals['positive'] += int(ok)
            totals['silent'] += int(not ok and trial == base)
            totals['cpu'] += int(cpu)
            totals['overhead'] += int(extra)+int(logs[-1].split()[1])
            totals['peak'] = max(totals['peak'], int(peak))
        if m == 'combined':
            frame = bytes.fromhex(msg+'4b65a5b20000')
            for arm in (1, 2):
                check_output(lines[(6 if observe else 5)+arm], True)
                start = (9 if observe else 13)+(arm-1)*4
                for j in range(4):
                    w = lines[start+j].split()
                    expected = int.from_bytes(frame[5*j:5*j+5], 'big')
                    require(w[0] == str(arm) and list(map(int, w[-3:])) == [expected]*3)
    print(dict(totals))


if __name__ == '__main__':
    inspect(Path(sys.argv[1]))
