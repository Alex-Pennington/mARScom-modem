# SPDX-License-Identifier: GPL-3.0-or-later
"""Public report constraints only. Inputs are two public comment bodies, no receipts."""
from collections import Counter
import csv
import itertools
import json
from pathlib import Path
import re
import sys

from pool_worker import design


def require(ok, name):
    if not ok:
        raise ValueError(name)


def replay(body):
    local = json.loads(Path(__file__).with_name('local-screen.json').read_text())
    cells = {}
    for line in body.splitlines():
        if re.match(r'^\| (short|long)-[0-7] \|', line):
            name, *data = map(str.strip, line.strip('|').split('|'))
            require(name not in cells and len(data) == 3, 'duplicate or invalid cell')
            cells[name] = [[int(v) for v in arm.split('/')] for arm in data]
    require(set(cells) == set(local['cells']), 'cell coverage')
    fields = ('exact', 'wrong', 'missing', 'veto')
    for name, counts in cells.items():
        for arm, values in zip(('f4', 'f2', 'guard'), counts):
            require(values == [local['cells'][name][arm].get(k, 0) for k in fields]
                    and sum(values) == 24, 'cell disagreement')
    for key, vals in local['paired_minus3'].items():
        a, _, b, metric = key.split('-')
        rows = [l.split('|') for l in body.splitlines() if l.startswith(f'| {a} to {b}, {metric} |')]
        require(len(rows) == 1 and list(map(int, rows[0][2:4])) ==
                [vals['gains'], vals['losses']], 'paired disagreement')
    return {k: v for k, v in cells.items() if not k.endswith('-7')}


def split(columns, total):
    # Allocate this row to four delivery types. Missing is the remainder.
    for row in itertools.product(*(range(min(total, v)+1) for v in columns[:4])):
        missing = total - sum(row)
        if 0 <= missing <= columns[4]:
            yield row + (missing,)


def possibilities(name, cell):
    (e, w, _, _), (e2, w2, m2, _), (eg, wg, mg, v) = cell
    # f2 exact retained / vetoed, f2 wrong retained / vetoed, missing.
    cols = (eg, e2-eg, wg, w2-wg, m2)
    require(min(cols) >= 0 and m2 == mg and v == cols[1]+cols[3], 'guard semantics')
    out = set()
    for wr in split(cols, w):
        left = tuple(a-b for a, b in zip(cols, wr))
        for ex in split(left, e):
            # First four are constrained by paired margins. Track the rest jointly.
            out.add((sum(ex[2:]), ex[1], wr[2]+wr[3], wr[2],
                     ex[2], ex[3], ex[4], ex[1] if name == 'short-1' else 0,
                     e-ex[0] if name == 'short-1' else 0))
    return out


def constrain(cells):
    # 212 - 2 f4 exacts stay f2 exact, 212 - 12 survive guard.
    # 12 - 8 f2 wrongs and 4 - 1 guarded wrongs were already wrong.
    target = (2, 12-2, 12-8, 4-1)
    states = {(0,)*9}
    for key, counts in cells.items():
        options = possibilities(key, counts)
        states = {t for s in states for o in options
                  if all(a+b <= k for a, b, k in zip(s, o, target))
                  for t in [tuple(a+b for a, b in zip(s, o))]}
    states = sorted(row[4:] for row in states if row[:4] == target)
    require(states, 'inconsistent margins')
    print('f4 exact -> retained wrong, vetoed wrong, missing, short-1 vetoed exact, short-1 lost exact')
    print('ranges', [(min(x), max(x)) for x in zip(*states)])
    print('attainable first three', sorted(set(row[:3] for row in states)))
    return states


CODES = 'EEE MMM WWW WEE MEM MWM WMW EME EWW'.split()


def endpoint(body):
    start = body.index('type,snr_db,')
    content = body[start:].split('```')[0].strip().splitlines()
    keys = 'type snr_db delay_ms power_db low_hz high_hz offset_hz'.split()
    lanes = ['arm', 'x86']
    table = list(csv.reader(content))
    require(table[0] == keys + [f'{a}_{c}' for a in lanes for c in CODES], 'transition labels')
    cells = {}
    for row in table[1:]:
        key = tuple(row[:7])
        require(key not in cells and len(row) == 25, 'duplicate or invalid cell')
        counts = list(map(int, row[7:]))
        require(min(counts) >= 0, 'negative count')
        cells[key] = [Counter(dict(zip(CODES, counts[i:i+9]))) for i in (0, 9)]
    require(len(cells) == 240, 'incomplete table')
    for i, lane in enumerate(lanes):
        expected = Counter((mode, str(snr), str(delay), str(power), str(lo), str(hi), str(offset))
                           for seed, snr, offset, _, delay, power, lo, hi, mode, _
                           in design(('aarch64', 'x86_64')[i])
                           if seed < 5000000 and not 4900000 <= seed < 4900016)
        require(expected == {k: c[i].total() for k, c in cells.items()}, 'frozen cell sizes')
        main = {k: c[i] for k, c in cells.items() if k[0] == 'dual' and k[1] != '8'}
        require(sum(c.total() for c in main.values()) == 10368 - i*16, 'primary coverage')
        for category, n in [('dual', 432), ('single', 288), ('null', 96)]:
            total = sum((c[i] for k, c in cells.items() if k not in main and k[0] == category), Counter())
            require(total.total() == n, 'control coverage')
            print(lane, category, dict(total))
        print(lane, 'primary', dict(sum(main.values(), Counter())))
        # Retrospective oracle upper bound for cell-level switches, never a fit.
        for policy, bad in [('P', ('MWM', 'EWW', 'EME')), ('L', ('EWW',))]:
            risky = [c for c in main.values() if any(c[k] for k in bad)]
            good = ['WEE', 'MEM'] if policy == 'P' else ['WEE']
            print(lane, policy, 'unsafe cells', len(risky),
                  'gains in those cells', sum(c[k] for c in risky for k in good))
    for policy, bad, good in [('P', ('MWM', 'EWW', 'EME'), ('WEE', 'MEM')),
                              ('L', ('EWW',), ('WEE',))]:
        shared = [c for k, c in cells.items() if k in main and
                  any(x[code] for x in c for code in bad)]
        print('common switch', policy, len(shared), 'unsafe settings, gains sacrificed',
              sum(x[code] for c in shared for x in c for code in good))
    losses = [k for k, c in cells.items() if any(x['EWW'] for x in c)]
    require(len(losses) == 1, 'loss cell')
    print('shared loss-cell settings', losses[0], [dict(x) for x in cells[losses[0]]])


if __name__ == '__main__':
    if len(sys.argv) != 3:
        sys.exit('bounds641.py COMMENT34 COMMENT39')
    constrain(replay(Path(sys.argv[1]).read_text()))
    endpoint(Path(sys.argv[2]).read_text())
