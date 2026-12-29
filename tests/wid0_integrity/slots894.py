# SPDX-License-Identifier: GPL-3.0-or-later
"""Sharp marginal bounds under published #39 counts and the identified loss."""
from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path
import sys

from bridge726 import require
from payload_audit import fixture, group
from pool_worker import design
from transfer875 import LANES, primary

LOSS = 4806902


def limits(n, hits, gains):
    require(0 <= hits <= n and 0 <= gains <= n, 'invalid slot count')
    return max(0, gains-(n-hits)), min(hits, gains)


def cells(data):
    free = defaultdict(list)
    reserved = []
    for lane, arch in LANES.items():
        for row in design(arch):
            if group(row) != 'primary':
                continue
            seed, snr, hz, _, lag, power, lo, hi, _, order = row
            key = lane, snr, (lag, power, lo, hi, hz)
            slot = (len(fixture(seed))//2, order)
            if seed == LOSS:
                reserved.append((key, slot))
            else:
                free[key].append(slot)
    require(len(reserved) == 1 and reserved[0][1] == (17, '10'), 'loss identity')
    require(set(data) == set(free) and sum(map(len, free.values())) == 20719, 'roster')
    groups = []
    for key, row in data.items():
        loss = int(key == reserved[0][0])
        require(row['EWW'] == loss and sum(row.values()) == len(free[key])+loss,
                'loss or cell mismatch')
        if row['WEE']:
            groups.append((key[0], free[key], row['WEE']))
    require(sum(g for _, _, g in groups) == 108, 'gain count')
    return groups


def bounds(groups, predicate):
    pairs = [limits(len(slots), sum(predicate(*s) for s in slots), gains)
             for _, slots, gains in groups]
    return tuple(map(sum, zip(*pairs)))


def fewest(groups):
    # A set of lengths covers a cell iff it offers enough distinct gain slots.
    rows = [(Counter(x for x, _ in slots), g) for _, slots, g in groups]
    rows.sort(key=lambda r: len(r[0])-r[1])
    universe = sorted(set().union(*(set(c) for c, _ in rows)))
    for n in range(1, 5):
        for lengths in combinations(universe, n):
            if all(sum(c[x] for x in lengths) >= g for c, g in rows):
                return n
    raise ValueError('more than four lengths needed')


def run(body):
    groups = cells(primary(body)[1])
    for lane in (*LANES, 'all'):
        rows = [r for r in groups if lane == 'all' or lane == r[0]]
        print(lane, 'cells', len(rows), 'gains', sum(r[2] for r in rows),
              'length', bounds(rows, lambda x,o: x == 17),
              'order', bounds(rows, lambda x,o: o == '10'),
              'joint', bounds(rows, lambda x,o: (x,o) == (17,'10')))
        lengths = {x for _, slots, _ in rows for x, _ in slots}
        print('largest single-length capacity',
              max(bounds(rows, lambda x,o: x == j)[1] for j in lengths),
              'minimum distinct', fewest(rows))


if __name__ == '__main__':
    run(Path(sys.argv[1]).read_text())
