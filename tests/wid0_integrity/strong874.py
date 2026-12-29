# SPDX-License-Identifier: GPL-3.0-or-later
"""Locate strong-control review sets from public #39 counts, without guessing identities."""
from collections import Counter, defaultdict
import csv
from itertools import product
from pathlib import Path
import sys

from bridge726 import coverage, require
from payload_audit import fixture, group
from pool_worker import tasks

LANES = {'arm': 'aarch64', 'x86': 'x86_64'}


def roster(arch):
    sets = defaultdict(list)
    for task, _, rows in tasks(arch):
        for i, row in enumerate(rows):
            if group(row) != 'strong':
                continue
            seed, _, hz, ppm, delay, db, lo, hi, _, order = row
            require(hz*20 == ppm*75, 'offset and clock')
            sets[delay, db, lo, hi, hz].append((task, i, seed, order))
    require(len(sets) == 54, 'settings')
    flat = [r for rows in sets.values() for r in rows]
    require(len({r[2] for r in flat}) == len({r[:2] for r in flat}) == 432, 'identities')
    for rows in sets.values():
        require(Counter(r[3] for r in rows) == {'01':4, '10':4}, 'order')
    return dict(sets)


def table(body):
    coverage(body)  # Includes the reviewed digest of the entire CSV.
    lines = body[body.index('type,snr_db,'):].split('```', 1)[0].strip().splitlines()
    result = {}
    for row in csv.DictReader(lines):
        if row['type'] != 'dual' or row['snr_db'] != '8':
            continue
        cell = (float(row['delay_ms']), *(int(row[k]) for k in
                ('power_db', 'low_hz', 'high_hz', 'offset_hz')))
        for lane in LANES:
            counts = tuple(int(row[lane+'_'+v]) for v in ('EEE','WWW','MMM'))
            require(sum(counts) == 8 and min(counts) >= 0 and (lane,cell) not in result,
                    'stable categories')
            result[lane,cell] = counts
    return result


def analyze(counts):
    sets = {lane:roster(arch) for lane,arch in LANES.items()}
    require(set(counts) == {(lane,k) for lane,r in sets.items() for k in r}, 'strong coverage')
    require(len({r[2] for s in sets.values() for rows in s.values() for r in rows}) == 864,
            'disjoint platforms')
    locations = {}
    for lane, other in [('arm','x86'), ('x86','arm')]:
        total = tuple(map(sum,zip(*(counts[lane,c] for c in sets[lane]))))
        require(total == ((417,3,12) if lane == 'arm' else (414,1,17)), 'control totals')
        for c, rows in sets[lane].items():
            if not counts[lane,c][1]:
                continue
            require(counts[lane,c][1] == 1, 'wrong multiplicity')
            flipped = (*c[:-1], -c[-1])
            locations[lane,c] = (rows, counts[lane,c], counts[lane,flipped],
                                 counts[other,c], counts[other,flipped])
    return locations


def bounds(locations):
    """Each of four published wrong rows can occupy any one of eight slots."""
    choices = [[((a,t), len(fixture(seed))//2, order) for t,_,seed,order in rows]
               for (a,_),(rows,*_) in locations.items()]
    require(len(choices) == 4, 'four controls')
    allocations = list(product(*choices))
    require(len(allocations) == 4096, 'assignments')
    return [(min(v), max(v)) for v in (
        [len({r[0] for r in x}) for x in allocations],
        [len({r[1] for r in x}) for x in allocations],
        [sum(r[2]=='10' for r in x) for x in allocations])]


def report(body):
    counts = table(body)
    for lane in LANES:
        for hz in (-75,75):
            print(lane, hz, tuple(map(sum,zip(*(v for (a,c),v in counts.items()
                                                  if a == lane and c[-1] == hz)))))
    locations = analyze(counts)
    for key,(rows,*cells) in locations.items():
        print(key, cells)
        print('possible batch/slot', ' '.join(f'{t[-4:]}/{i}' for t,i,_,_ in rows))
        print('possible truth bytes', sorted(len(fixture(seed))//2 for _,_,seed,_ in rows))
    print('bounds on tasks, lengths, P-first', bounds(locations))
    print('distinct platform tasks', len({(a,t) for (a,_),(rows,*_) in locations.items()
                                          for t,_,_,_ in rows}))


if __name__ == '__main__':
    report(Path(sys.argv[1]).read_text())
