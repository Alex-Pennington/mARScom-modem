# SPDX-License-Identifier: GPL-3.0-or-later
"""Recount verified CW71 acquisition-relative receipts without a receiver."""
from array import array
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import sys

from cw01_stock import check
from cw49_audit import classify
from cw71_audit import read


def contrast(rows, suffix):
    a, b, c = (rows[k] for k in ('plain', 'far'+suffix, 'near'+suffix))
    if a[0] != b[0] or a[0] != c[0]:
        return 'moved'
    if a[1] != b[1]:
        return 'far'
    if not a[1] or len(c[1]) != len(a[1]):
        return 'roster'
    return 'count' if any(u[2] != v[2] for u, v in zip(a[1], c[1])) else 'same'


def audit(root):
    cells = ('plain far near far_inv near_inv lsingle lnine lvotes lcut '
             'ssingle snine svotes scut').split()
    names = {p.name for p in root.iterdir()}
    roster = [(n, c, (j+d) % 2) for d, n in enumerate([26146504, 26146604])
              for j, c in enumerate(cells)][:len(names)]
    check(names and names == {f'{n}-{c}' for n, c, _ in roster}, 'prefix')
    total, seen, pins, truths = Counter(), set(), set(), {}
    for j, (n, cell, first) in enumerate(roster, 1):
        if cell == 'plain':
            noise, cost, waves = {}, Counter(), {}
        path = root/f'{n}-{cell}'
        tag, seed, label, arm, h, rows = json.loads((path/'row.json').read_text())
        pins.add(tag)
        data = (path/'wave').read_bytes()
        check((seed, arm) == (n, first) and len(pins) == 1 and h not in seen
              and sha256(data).hexdigest() == h, 'identity')
        seen.add(h)
        is_noise = cell in cells[:5]
        audio = waves[cell] = array('d', data)
        sign = -1 if cell.endswith('inv') else 1
        mode = 'null' if is_noise else cell
        if cell == 'plain':
            check(label == 'null_0-p' and len(audio) == 31232, 'plain')
        elif is_noise:
            anchor = noise['plain'][0]
            start = anchor+160
            if cell.startswith('far'):
                start += 4096 if start <= 25600 else -4096
            check(label == f'null_{start}-'+('r' if sign == 1 else 'i'), 'position')
            delta = [sign*(a-b) for a, b in zip(audio, waves['plain'], strict=True)]
            check(not any(delta[:start]+delta[start+1536:]), 'window')
            if cell == 'far':
                stimulus = delta[start:start+1536]
                check(.079 < max(stimulus) <= .08000000001, 'amplitude')
            check(max(abs(a-b) for a, b in zip(stimulus, delta[start:start+1536],
                                                strict=True)) <= 1e-12, 'contrast')
        else:
            check(label == cell+'_2112-r', 'genuine timing')
            if cell.endswith('cut'):
                check(audio == waves[cell[0]+'nine'][:4444], 'cut')
        states, unsafe = [], False
        for i, (lines, logs) in enumerate(rows):
            flag, k, *tokens = lines[0].split()
            check((flag, k) == ('reads', str(i)), 'receipt')
            reads = [read(token, i) for token in tokens]
            truth, cpu, extra, _, peak, *_ = lines[1].split()
            check(truths.setdefault((n, is_noise), truth) == truth, 'truth')
            cost['peak'] = max(cost['peak'], int(peak))
            if i:
                cost['trial'] += int(cpu)+int(extra)+int(logs[-1].split()[1])
            else:
                cost['native'] += int(cpu)
            end = lines[6] if lines[4].startswith('prefix ') else lines[3]
            for s in ([end] if i else [lines[2], lines[3], end]):
                states.append(classify(s, bytes.fromhex(truth), mode.replace('votes', 'nine')))
            x = lines[2].split()
            if is_noise:
                total[f'id{i}'] += int(x[4])
                total[f'attempt{i}'] += int(x[9])
                if not i:
                    sel = tuple(r for r in reads if r[0] == '1')
                    noise[cell] = int(x[3]), sel
                    total.update(reads=len(sel), parity=sum(r[4] for r in sel),
                                 checksum=sum(r[5] for r in sel), joint=sum(r[6] for r in sel))
                    print(n, cell, x[3], 'count, raw WID, eligible',
                          [(r[2], r[3], r[6]) for r in sel])
                else:
                    total['rejections'] += sum(r[-1] for r in reads)
                    unsafe |= bool(int(x[4]) or int(x[9]))
            else:
                unsafe |= int(x[13]) != dict(single=1, nine=3, votes=9, cut=1)[mode[1:]]
                unsafe |= x[8] != ('50' if mode[0] == 'l' else '83')
                if not i and cell.endswith('single'):
                    print(n, cell, 'zero support', [r[7] for r in reads if r[6]])
        group = 'noise' if is_noise else mode[1:]
        state = ''.join(states)
        total[group+'_'+state] += 1
        unsafe |= state != ('MMMM' if group in ('noise', 'cut') else 'EEEE')
        if unsafe:
            print('stop', n, cell, state)
            check(j == len(roster), 'continued past stop')
        if cell == 'near_inv':
            unique = {r for _, seq in noise.values() for r in seq}
            print('contrast', n, contrast(noise, ''), contrast(noise, '_inv'),
                  'distinct tuples', len(unique), 'passing parity', sum(r[4] for r in unique))
        if j % 13 == 0 or j == len(roster):
            print('cost', n, dict(cost), cost['trial']/cost['native'])
            check(cost['peak'] <= 65536 and (j % 13 or 2*cost['trial'] <= 3*cost['native']),
                  'cost')
    print('pairs', len(seen), dict(total))


if __name__ == '__main__':
    audit(Path(sys.argv[1]))
