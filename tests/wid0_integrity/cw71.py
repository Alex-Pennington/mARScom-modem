# SPDX-License-Identifier: GPL-3.0-or-later
"""CW71. Capture once, or verify the archived paired prefix without decoding."""
from array import array
from collections import Counter
import json
import math
from pathlib import Path
import sys

from cw01_stock import ROOT, check
from cw02 import digest
from cw35 import parity
import cw49
from cw71_build import key

DRAWS = (26146304, 26146404)
VOTES = {'single': 1, 'nine': 3, 'votes': 9, 'cut': 1}
START = {'l': 13952, 'e': 1920}
SIZE = 1536


def roster():
    cells = ['null-'+p for p in 'ple']
    cells += [w+m+'-'+p for p in 'ple' for w in 'ls' for m in VOTES
              if not (p == 'l' and m == 'cut')]
    for d, seed in enumerate(DRAWS):
        for j, cell in enumerate(cells):
            yield seed, cell, (d+j) % 2


def samples(waves, cell):
    mode, p = cell.split('-')
    x = waves[cell]
    check(len(x) and all(map(math.isfinite, x)), 'invalid waveform')
    if mode == 'null':
        check(len(x) == 31232, 'noise length')
    if mode.endswith('cut'):
        check(len(x) == 4444 and x == waves[mode[0]+'nine-'+p][:4444], 'cut')
    if p == 'p':
        return
    y = waves[mode+'-p']
    start = START[p]
    stop = start+SIZE
    check(len(x) == len(y) >= stop and x[:start] == y[:start] and x[stop:] == y[stop:],
          'sweep extent')
    for i in range(SIZE):
        edge = min(96, i, SIZE-1-i)/96
        phase = .73 + math.tau*(1734+120*i/(SIZE-1))*i/9600
        check(abs(x[start+i]-y[start+i]-.08*edge*math.cos(phase)) <= 1e-12, 'sweep')


def exposure(reads):
    t = Counter()
    for fixed, route, raw, valid, reject, good, q, fields in reads:
        if fixed != 1:
            continue
        n = sum(map(parity, fields))
        joint = n == 1 and bool(valid)
        check(joint == (q >= 0), 'guard eligibility')
        t.update(single=1, count=int(n > 0), checksum=int(valid), joint=int(joint))
    return t


def signals(mode, x):
    check(int(x[13]) == VOTES[mode[1:]], 'vote count')


def compare(stored, p, reads, acq):
    single = [r for r in reads if r[0] == 1]
    stored[p] = (single, acq)
    if p == 'p':
        return
    before, position = stored['p']
    fields = {'route': 1, 'count': 7, 'wid': 2, 'support': 6}
    changed = [k for k, i in fields.items()
               if [r[i] for r in before] != [r[i] for r in single]]
    print('placement', p, 'changed', changed, 'acquisition', position, acq,
          'single', len(before), len(single), 'tuple_change', before != single)


def collect(root, build, verify):
    check(not root.is_relative_to(ROOT) and not build.is_relative_to(ROOT), 'external only')
    tag = key(build)
    if not verify:
        root.mkdir(mode=0o700)
    seen, names, exposed = set(), set(), set()
    truths = {}
    total = Counter()
    for i, (n, cell, arm) in enumerate(roster(), 1):
        if i % 25 == 1:
            waves, stored, draw = {}, {}, Counter()
        mode, p = cell.split('-')
        folder = root/f'{n}-{cell}'
        names.add(folder.name)
        if not verify:
            cw49.capture(folder, build, tag, n, cell, arm)
        saved, seed, label, first, h, rows = json.loads((folder/'row.json').read_text())
        check((saved, seed, label, first) == (tag, n, cell, arm) and
              h not in seen and h == digest(folder/'wave'), 'identity')
        seen.add(h)
        waves[cell] = array('d', (folder/'wave').read_bytes())
        samples(waves, cell)
        noise = mode == 'null'
        score_as = mode.replace('votes', 'nine')
        x = rows[0][0][2].split()
        print('pair', i, n, cell, 'id', x[4:9], 'votes', x[13],
              'attempt/end', x[9:12], flush=True)
        truth, t = cw49.score(n, score_as, h, rows)
        check(truths.setdefault((n, noise), truth) == truth, 'changed truth')
        native, trial = [cw49.unpack(r, a)[1] for a, r in enumerate(rows)]
        if noise:
            u = exposure(native)
            compare(stored, p, native, x[3])
            if u['joint']:
                exposed.add(n)
            t.update(u)
            t['noise'] += 1
            print('noise', dict(u), 'eligible support', [r[6] for r in native if r[6] >= 0],
                  'rejected', t['rejected'], 'removals', t['ids_removed'], t['attempts_removed'])
        else:
            signals(mode, x)
            check(not t['rejected'] and native == trial, 'changed positive or cut')
        peak = t.pop('rss')
        for c in (draw, total):
            c.update(t)
            c['rss'] = max(c['rss'], peak)
        if i % 25 == 0:
            print('draw', n, dict(draw), flush=True)
            check(draw['records'] == 25 and draw['noise'] == 3 and draw['positive'] == 18
                  and draw['cut'] == 4 and draw['rss'] <= 65536
                  and 2*draw['joint_ns'] <= 3*draw['base_ns'], 'draw gate')
    check(key(build) == tag and len(names) == 50 and names == {p.name for p in root.iterdir()}
          and len(set(truths.values())) == 4, 'coverage')
    print('total', dict(total), 'exposed draws', sorted(exposed))
    return 0 if len(exposed) == 2 else 3


if __name__ == '__main__':
    check(len(sys.argv) == 4 and sys.argv[1] in ('run', 'verify'), 'usage')
    sys.exit(collect(Path(sys.argv[2]).resolve(), Path(sys.argv[3]).resolve(),
                     sys.argv[1] == 'verify'))
