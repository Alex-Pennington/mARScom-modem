# SPDX-License-Identifier: GPL-3.0-or-later
"""Disjoint weak-seed check of four settings fixed from the strong controls."""
from collections import Counter
import csv
from pathlib import Path
import sys

from pool_worker import design
from strong874 import LANES, analyze, group, require, table


def primary(body):
    chosen = analyze(table(body))  # pins the full source before reading weak cells
    lines = body[body.index('type,snr_db,'):].split('```',1)[0].strip().splitlines()
    data = {}
    for row in csv.DictReader(lines):
        if row['type'] != 'dual' or row['snr_db'] == '8':
            continue
        cell = (float(row['delay_ms']), *(int(row[k]) for k in
                ('power_db', 'low_hz', 'high_hz', 'offset_hz')))
        for lane in LANES:
            key = (lane, int(row['snr_db']), cell)
            require(key not in data, 'duplicate')
            data[key] = Counter({k.split('_')[1]: int(v) for k,v in row.items()
                                 if k.startswith(lane+'_')})
    expected = Counter((lane,t[1],(t[4],t[5],t[6],t[7],t[2]))
                       for lane,arch in LANES.items() for t in design(arch)
                       if group(t) == 'primary')
    require(expected == {k:sum(c.values()) for k,c in data.items()}
            and sum(expected.values()) == 20720, 'primary roster')
    return chosen, data


def outcomes(c, policy):
    return tuple(sum(v for k,v in c.items() if k[policy] == label) for label in 'EWM')


def excess(a,b):
    require(a.total() and b.total(), 'empty comparison')
    return outcomes(a,0)[1]*b.total() > outcomes(b,0)[1]*a.total()


def compare(body):
    chosen, data = primary(body)
    require(sum(c['WEE'] for c in data.values()) == 108 and
            sum(c['EWW'] for c in data.values()) == 1, 'primary changes')
    seen = set()
    for side in ('original','other'):
        passes = []
        for lane in LANES:
            selected = [c for a,c in chosen if (a == lane) == (side == 'original')]
            for snr in (-5,-3,-1):
                arms = []
                for sign in (1,-1):
                    counts = Counter()
                    for c in selected:
                        key = (lane,snr,(*c[:-1],c[-1]*sign))
                        require(key not in seen, 'repeated cell')
                        seen.add(key)
                        counts.update(data[key])
                    arms.append(counts)
                passes.append(excess(*arms))
                print(side, lane, snr, [(c.total(),outcomes(c,0),outcomes(c,2)) for c in arms],
                      passes[-1])
        print(side, 'strata with excess', sum(passes), 'of', len(passes), 'all', all(passes))
    require(len(seen) == 48, 'strata')


if __name__ == '__main__':
    compare(Path(sys.argv[1]).read_text())
