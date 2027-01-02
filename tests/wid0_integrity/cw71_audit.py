# SPDX-License-Identifier: GPL-3.0-or-later
"""Independent trace recount after CW71 verification, including a stopping row."""
from array import array
from collections import Counter
from hashlib import sha256
import json
import math
from pathlib import Path
import sys

from cw01_stock import check
from cw49_audit import classify


def ordered(names):
    cases = ('null-p null-l null-e lsingle-p lnine-p lvotes-p lcut-p '
             'ssingle-p snine-p svotes-p scut-p lsingle-l lnine-l lvotes-l '
             'ssingle-l snine-l svotes-l lsingle-e lnine-e lvotes-e lcut-e '
             'ssingle-e snine-e svotes-e scut-e').split()
    seq = [(n, cell, (d+j) % 2) for d, n in enumerate((26146304, 26146404))
           for j, cell in enumerate(cases)][:len(names)]
    check(names and names == {f'{n}-{c}' for n, c, _ in seq}, 'unexpected prefix')
    return seq


def bits(x, groups):
    return all(((x >> i) ^ (x >> a) ^ (x >> b) ^ (x >> c)) & 1 == 0
               for i, a, b, c in groups)


def read(token, arm):
    fixed, route, raw, valid, veto, _, support, *fields = token.split('/')
    raw, support = int(raw), float(support)
    fields = tuple(map(int, fields))
    counts = [b & 31 for b in fields if bits(b, [(7, 1, 2, 3), (6, 2, 3, 4), (5, 0, 1, 2)])]
    good = raw >= 0 and bits(raw, [(2, 9, 8, 7), (1, 7, 6, 5), (0, 5, 4, 3)])
    check(bool(counts) == (raw >= 0) and int(valid) == good, 'header consistency')
    eligible = fixed == '1' and len(counts) == 1 and good
    check(0 <= support <= 1.00000000001 if eligible else support == -1, 'support')
    check(int(veto) == bool(arm and eligible and (counts[0] or support < .35)), 'rejection')
    return fixed, route, fields, raw, bool(counts), good, eligible, support, int(veto)


def recount(root):
    order = ordered({p.name for p in root.iterdir()})
    seen, pins, totals, msgs = set(), set(), Counter(), {}
    for j, (n, cell, first) in enumerate(order, 1):
        if j % 25 == 1:
            w, cost, positions = {}, Counter(), {}
        path = root/f'{n}-{cell}'
        tag, seed, label, arm, h, rows = json.loads((path/'row.json').read_text())
        pins.add(tag)
        data = (path/'wave').read_bytes()
        check((n, cell, first) == (seed, label, arm) and len(pins) == 1
              and sha256(data).hexdigest() == h and h not in seen, 'identity')
        seen.add(h)
        mode, p = cell.split('-')
        noise, cut = mode == 'null', mode.endswith('cut')
        w[cell] = array('d', data)
        if cut:
            check(w[cell] == w[mode[0]+'nine-'+p][:4444], 'cut')
        if p != 'p':
            base = w[mode+'-p']
            diff = [i for i, (a, b) in enumerate(zip(base, w[cell], strict=True)) if a != b]
            start = 13952 if p == 'l' else 1920
            check(diff[0] == start+1 and diff[-1] == start+1534, 'placement')
            x = [w[cell][k]-base[k] for k in range(start, start+1536)]
            if cell == 'null-l':
                sweep = x
            check(all(abs(a-b) <= 1e-12 for a, b in zip(sweep, x)), 'unmatched sweep')
        states, votes, unsafe = [], [], False
        for i, (lines, logs) in enumerate(rows):
            flag, k, *tokens = lines[0].split()
            check(flag == 'reads' and k == str(i), 'arm order')
            reads = [read(token, i) for token in tokens]
            truth, native, shadow, _, peak, *_ = lines[1].split()
            check(msgs.setdefault((n, noise), truth) == truth, 'truth')
            cost['peak'] = max(cost['peak'], int(peak))
            if i == 0:
                cost['native'] += int(native)
            else:
                cost['trial'] += int(native)+int(shadow)+int(logs[-1].split()[1])
            end = lines[6] if lines[4].startswith('prefix ') else lines[3]
            fields = lines[2].split()
            votes.append(int(fields[13]))
            for line in ([lines[2], lines[3], end] if not i else [end]):
                states.append(classify(line, bytes.fromhex(truth), mode.replace('votes', 'nine')))
            if noise:
                totals[f'id{i}'] += int(fields[4])
                totals[f'attempt{i}'] += int(fields[9])
                unsafe |= bool(i and (int(fields[4]) or int(fields[9])))
                if not i:
                    single = [r for r in reads if r[0] == '1']
                    positions[p] = (int(fields[3]), tuple(single))
                    totals.update(single=len(single), parity=sum(r[4] for r in single),
                                  checksum=sum(r[5] for r in single),
                                  joint=sum(r[6] for r in single))
                else:
                    totals['reject'] += sum(r[-1] for r in reads)
            else:
                expected = {'cut': 1, 'single': 1, 'nine': 3, 'votes': 9}[mode[1:]]
                unsafe |= votes[-1] != expected or fields[8] != ('50' if mode[0] == 'l' else '83')
                if mode.endswith('single') and not i:
                    print('support', n, cell, [r[7] for r in reads if r[6]])
        state = ''.join(states)
        unsafe |= state != ('MMMM' if noise or cut else 'EEEE')
        totals[('noise' if noise else mode[1:])+'_'+state] += 1
        if unsafe:
            print('stop', j, cell, votes, state)
            check(j == len(order), 'continued past adverse row')
        if j % 25 == 0 or j == len(order):
            print('noise', n, {p: (a, len(r), len(set(r))) for p, (a, r) in positions.items()},
                  'distinct single sequences', len({r for a, r in positions.values()}))
            print('cost', n, dict(cost), cost['trial']/cost['native'])
            check(cost['peak'] <= 65536 and (j % 25 or 2*cost['trial'] <= 3*cost['native']),
                  'cost')
    print('pairs', len(seen), dict(totals))


if __name__ == '__main__':
    recount(Path(sys.argv[1]))
