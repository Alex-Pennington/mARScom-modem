# SPDX-License-Identifier: GPL-3.0-or-later
"""Conditional CW71 WID check. No decoding of the archived comparison."""
from array import array
from collections import Counter
from hashlib import sha256
import json
import math
from pathlib import Path
import sys

from cw01_stock import ROOT, check
from cw02 import digest
from cw71_audit import read
from cw71_lock_build import key
import cw49
import cw71
import cw71_lock as lock


def sweep(i):
    if i < 0 or i >= 1536:
        return 0.
    phase = .73+math.tau*(1734+120*i/1535)*i/9600
    return .08*min(1, i/96, (1535-i)/96)*math.cos(phase)


def compare(a, b):
    if a[0] != b[0]:
        return 'lock'
    if not a[1] or [x[:3] for x in a[1]] != [x[:3] for x in b[1]]:
        return 'route or count'
    return 'wid' if [x[3] for x in a[1]] != [x[3] for x in b[1]] else 'unchanged'


def details(row, arm):
    lines = row[0]
    x = lines[2].split()
    reads = [read(t, arm) for t in lines[0].split()[2:]]
    return (x[2:4], [r for r in reads if r[0] == '1'])


def previous(old, base):
    waves, data = {}, {}
    for d, n in enumerate(lock.DRAWS):
        for j, cell in enumerate(lock.CELLS):
            path = old/f'{n}-{cell}'
            tag, seed, label, arm, h, rows = json.loads((path/'row.json').read_text())
            samples = (path/'wave').read_bytes()
            check((tag, seed, arm) == (base, n, (d+j) % 2)
                  and sha256(samples).hexdigest() == h and h not in waves, 'prior identity')
            waves[h] = True
            if cell == 'plain' or cell not in lock.NOISE:
                check(label == ('null_0-p' if cell == 'plain' else cell+'_2112-r'), 'anchor')
                data[n, cell] = array('d', samples), rows[0]
    return set(waves), data


def check_delta(x, y, start, sign, noise):
    check(len(x) == len(y) >= start+1536 and all(map(math.isfinite, x)), 'samples')
    lo = start if noise else 2112
    hi = start+1536
    check(x[:lo] == y[:lo] and x[hi:] == y[hi:], 'exterior')
    for i in range(lo, hi):
        delta = sign*sweep(i-start) - (0 if noise else sweep(i-2112))
        check(abs(x[i]-y[i]-delta) <= 1e-12, 'sweep contrast')


def collect(root, build, old, verify):
    check(all(not p.is_relative_to(ROOT) for p in (root, build, old)), 'external only')
    base = key(build)
    tag = base+' '+digest(Path(__file__))
    seen, prior = previous(old, base)
    if not verify:
        root.mkdir(mode=0o700)
    names, exposed, total = set(), set(), Counter()
    for d, n in enumerate(lock.DRAWS):
        waves, draw = {}, Counter()
        for j, cell in enumerate(('plus', 'minus')+lock.CELLS[5:]):
            first, noise = (j+d) % 2, j < 2
            y, ref = prior[n, 'plain' if noise else cell]
            m = 'null' if noise else cell
            start = (int(ref[0][2].split()[3]) if noise else 1952)+672
            sign = -1 if cell == 'minus' else 1
            arg = f'{m}_{start}-'+('i' if sign == -1 else 'r')
            path = root/f'{n}-{cell}'
            names.add(path.name)
            if not verify:
                cw49.capture(path, build, tag, n, arg, first)
            k, seed, label, arm, h, rows = json.loads((path/'row.json').read_text())
            check((k, seed, label, arm) == (tag, n, arg, first)
                  and h not in seen and digest(path/'wave') == h, 'identity')
            seen.add(h)
            x = waves[cell] = array('d', (path/'wave').read_bytes())
            check_delta(x, y, start, sign, noise)
            if cell.endswith('cut'):
                check(len(x) == 4444 and x == waves[cell[0]+'nine'][:4444], 'cut prefix')
            print(n, cell, start, rows[0][0][2].split()[3:14], flush=True)
            msg, t = cw49.score(n, m.replace('votes', 'nine'), h, rows)
            check(ref[0][1].split()[0] == msg.hex(), 'payload drift')
            a, b = (details(row, i) for i, row in enumerate(rows))
            if noise:
                kind = compare(details(ref, 0), a)
                u = cw71.exposure(cw49.unpack(rows[0], 0)[1])
                check(u['joint'] == sum(r[6] for r in a[1]), 'joint recount')
                if u['joint']:
                    exposed.add(n)
                t.update(u)
                t['noise'] += 1
                t[kind] += 1
                print('contrast', kind, [(r[2], r[3], r[6]) for r in a[1]],
                      'trial support', [r[7] for r in b[1] if r[6]], dict(u))
            else:
                cw71.signals(m, rows[0][0][2].split())
                check(a == b and not t['rejected'], 'control change')
            peak = t.pop('rss')
            for c in (draw, total):
                c.update(t)
                c['rss'] = max(c['rss'], peak)
        print('draw', n, dict(draw), flush=True)
        check(draw['records'] == 10 and draw['positive'] == 6 and draw['cut'] == 2
              and draw['noise'] == 2 and draw['rss'] <= 65536
              and 2*draw['joint_ns'] <= 3*draw['base_ns'], 'draw gate')
    check(base == key(build) and len(names) == 20
          and names == {p.name for p in root.iterdir()}, 'coverage')
    print('total', dict(total), 'exposed', sorted(exposed))
    return 0 if total['wid'] and len(exposed) == 2 else 3


if __name__ == '__main__':
    check(len(sys.argv) == 5 and sys.argv[1] in ('run', 'verify'), 'usage')
    sys.exit(collect(*(Path(p).resolve() for p in sys.argv[2:]), verify=sys.argv[1] == 'verify'))
