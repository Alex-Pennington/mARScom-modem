# SPDX-License-Identifier: GPL-3.0-or-later
"""Post hoc cross-check of saved CW60 words. Never invoke the receiver."""
from array import array
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import sys

from cw01_stock import check
from cw45_audit import MARKER
from cw49_audit import classify
import cw05
import cw59
import cw60


def contrast(rows, expected):
    """Use 40-bit words, not counts of disagreements with the payload."""
    values = {}
    for row in rows:
        tag, index, packed, reach, quality, da, db = row.split()
        i, w = int(index), int(packed)
        check(tag == 'mix60' and i not in values and 0 <= w < 2**40, 'decision')
        check(abs(int(reach)) <= 128 and (i or float(da) == 0)
              and (i != 15 or float(db) == 0), 'edge')
        values[i] = w
    check(set(values) == set(range(16)), 'missing combination')
    a, b = values[0], values[15]
    singles = [j for j in (1, 2, 4, 8) if values[j] == b and a != b]
    necessary = [j for j in (1, 2, 4, 8) if values[15-j] != b]
    edges = [sum(values[i] != values[i+j] for i in values if i & j == 0)
             for j in (1, 2, 4, 8)]
    return dict(changed=(a ^ b).bit_count(), native=(a ^ expected).bit_count(),
                filtered=(b ^ expected).bit_count(), sufficient=singles, necessary=necessary,
                edge_counts=edges, tracking_only=a != b and values[14] == b, tail_only=a != b and values[1] == b)


def blind(lines):
    """Independent check on raw receiver fields, without any reference bits."""
    x = lines[2].split()
    pos, = [i for i, line in enumerate(lines) if line.startswith('observer ')]
    _, _, _, active, end, p, q, *limit = lines[pos].split()
    if active != '1' or end != p or p != q or limit != ['0']*3:
        return False
    if x[2] != '1' or x[4:11] != '1 0 1 7 17 1 1'.split():
        return False
    actual = bytes.fromhex(x[17])
    if len(actual) < 10 or int(x[11]) != 8*len(actual):
        return False
    v, w = [line.split() for line in lines[pos+1:pos+3]]
    if any(r[4:13] != x[4:13] for r in (v, w)) or v[17] != w[17]:
        return False
    proposed = bytes.fromhex(v[17])
    if len(proposed) != len(actual) or actual == proposed:
        return False
    if any(a != b and not 5 <= j < 10 for j, (a, b) in enumerate(zip(actual, proposed))):
        return False
    full = (proposed + MARKER).ljust(int(x[12])*5, bytes(1))
    if len(full) != int(x[12])*5:
        return False
    for arm in ('1', '2'):
        stages = [line.split() for line in lines[pos+3:] if line.startswith(arm+' ')]
        if len(stages) != int(x[12]):
            return False
        for k in (4, 5, 6):
            if b''.join(int(row[k]).to_bytes(5, 'big') for row in stages) != full:
                return False
    return True


def paired_flag(arms):
    result = []
    for lines, logs in arms:
        stop = next((i for i, r in enumerate(lines) if r.startswith(('native60 ', 'cost60 '))),
                    len(lines))
        base = lines[:stop]
        i = int(base[0].split()[1])
        _, _, _, (times, views, stages) = cw59.split([base, logs], i)
        original = cw59.flag(cw05.parse(base[2]), times, [v[2] for v in views], stages)
        check(blind(base) == original, 'raw and frozen predicate disagree')
        result.append(original)
    check(result[0] == result[1], 'flag drift')
    return result[0]


def validate_cut(root, n, m, wave):
    if m not in ('cut', 'partial'):
        return
    def read(mode):
        return (root/f'{n}-{mode}'/'wave').read_bytes()
    if m == 'cut':
        check(wave == read('clean')[:24192*8], 'clean prefix')
    elif (root/f'{n}-combined').exists():
        check(wave == read('combined')[:26752*8], 'stress prefix')
    else:
        # The long partner is unobserved. Check the additive contrast on saved samples only.
        y, p, s, d = [array('d', v) for v in (wave, read('dip'), read('third'), read('dual'))]
        check(len(y) == 26752 and all(abs(y[i]-p[i]-s[i]+d[i]) < 1e-12 for i in range(len(y))),
              'unmatched partial')
        print(n, 'partial additive check only, full partner absent')


def audit(root, old=False):
    seen, totals, active, moved = set(), Counter(), set(), set()
    cpu = Counter()
    roster = list(cw59.roster() if old else cw60.roster())
    if not old:
        roster = roster[:19]
    check({p.name for p in root.iterdir()} == {f'{n}-{m}' for n, m, _ in roster}, 'roster')
    for seed, mode, order in roster:
        p = root/f'{seed}-{mode}'
        _, n, m, first, h, arms = json.loads((p/'row.json').read_text())
        check(p.name == f'{n}-{m}' and h not in seen and first in (0, 1)
              and sha256((p/'wave').read_bytes()).hexdigest() == h, 'identity')
        check((n, m, first) == (seed, mode, order), 'order')
        seen.add(h)
        validate_cut(root, n, m, (p/'wave').read_bytes())
        flag = paired_flag(arms)
        (a, _), (b, log) = arms
        msg = bytes.fromhex(a[1].split()[0])
        check(msg == bytes.fromhex(b[1].split()[0]) and len(msg) == 15-n%2, 'truth')
        records = (a[2], a[3], a[6] if a[4].startswith('prefix ') else a[3],
                   b[6] if b[4].startswith('prefix ') else b[3])
        outcome = ''.join(classify(row, msg, m) for row in records)
        totals[outcome if m in ('dual', 'dip', 'third', 'combined') else m+'_'+outcome] += 1
        if m in ('clean', 'other'):
            check(outcome == 'EEEE', 'positive')
        elif m in ('partial', 'cut', 'null', 'nullcw'):
            check(outcome == 'MMMM', 'negative')
        if m.startswith('null'):
            check(all(s.split()[k] == '0' for s in records for k in (4, 9, 10)), 'noise')
        totals['exact_final'] += int(outcome[-1] == 'E')
        totals['false_flags'] += int(flag and outcome[-1] == 'E')
        totals['flags'] += int(flag)
        j = next(j for j, r in enumerate(a) if r.startswith('observer '))
        if int(a[j].split()[3]):
            totals['scanned'] += 1
            passes = a[7].split()
            check(passes[0] == '0' and len(passes) == 7, 'missing native word two')
            if outcome[0] == 'E':
                totals['exact_competing'] += int(passes[4] != passes[5])
            if all(a[j+t].split()[10] == '1' for t in (1, 2)):
                totals['two_ends'] += 1
                totals['exact_with_two_ends'] += int(outcome[0] == 'E')
        if flag:
            check(outcome == 'WWWW' and len(set(records)) == 1, 'not a shared wrong')
            check(all(bytes.fromhex(a[t].split()[17]) == msg for t in (4, 5, j+1, j+2)),
                  'incorrect shadow')
            check(a[8].split()[4:7] == [str(int.from_bytes(msg[10:15], 'big'))]*3,
                  'competing third pass')
            expected2 = int.from_bytes(msg[5:10], 'big')
            print(n, 'word 2 errors', [(int(x)^expected2).bit_count() for x in a[7].split()[4:7]])
        if outcome[0] == 'W':
            w = bytes.fromhex(a[2].split()[17])
            print(n, m, outcome, 'native payload bit errors',
                  [sum((x ^ y).bit_count() for x, y in zip(msg[k:k+5], w[k:k+5])) for k in (0, 5, 10)])
        if old:
            continue
        raw, diag, _, _ = cw60.split(arms[0], len((p/'wave').read_bytes())//8)
        # The frozen scorer stops on delivery before it can check these crossings.
        cw60.inspect(raw, diag, m, msg, n)
        cpu['native'] += int(a[1].split()[1])
        cpu['cw49'] += sum(map(int, b[1].split()[1:3])) + int(log[-1].split()[1])
        cpu['cw59'] += int(next(s for s in b if s.startswith('observer ')).split()[1])
        cpu['cw60'] += int(b[-1].split()[1])
        cpu['peak'] = max(cpu['peak'], *(int(r[-1].split()[2]) for r in (a, b)))
        expected = int.from_bytes((msg+MARKER)[10:15], 'big')
        rows, paired = [[s for s in lines if s.startswith(('filter60 ', 'state60 ', 'mix60 '))]
                        for lines, _ in arms]
        check(rows == paired, 'unpaired observations')
        for i, row in enumerate(rows):
            if not row.startswith('state60 '):
                continue
            size = int(rows[i-1].split()[1])
            result = contrast(rows[i+1:i+17], expected)
            print(n, m, outcome, size, result)
            active.add((n, m))
            totals['views'] += 1
            if result['changed']:
                moved.add((n, m))
                totals['changed'] += 1
    print(len(seen), 'pairs', dict(totals))
    if not old:
        print('active inputs', len(active), 'changed inputs', len(moved))
        print('thread ns and peak KiB', dict(cpu))
    check(totals['flags'] == (0 if old else 1) and not totals['false_flags'], 'flag counts')
    return seen


if __name__ == '__main__':
    current = audit(Path(sys.argv[1]))
    if len(sys.argv) == 3:
        previous = audit(Path(sys.argv[2]), True)
        check(current.isdisjoint(previous), 'shared audio')
