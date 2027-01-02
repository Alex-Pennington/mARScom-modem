# SPDX-License-Identifier: GPL-3.0-or-later
"""CW71. Acquisition-relative offline stimulus, fixed arms and safety stops."""
from array import array
from collections import Counter
import json
import math
from pathlib import Path
import sys

from cw01_stock import ROOT, check
from cw02 import digest
import cw49
import cw71
from cw71_lock_build import key

DRAWS = (26146504, 26146604)
NOISE = ('plain', 'far', 'near', 'far_inv', 'near_inv')
CELLS = NOISE + tuple(w+m for w in 'ls' for m in ('single', 'nine', 'votes', 'cut'))


def position(cell, anchor):
    if cell == 'plain':
        return 0
    if cell not in NOISE:
        return 2112
    near = anchor+160
    check(anchor >= 0 and near+1536 <= 31232, 'no complete window')
    if cell.startswith('far'):
        return near+4096 if near+4096+1536 <= 31232 else near-4096
    return near


def timing(observations, suffix):
    base, near, far = (observations[k] for k in ('plain', 'near'+suffix, 'far'+suffix))
    if near[0] != base[0] or far[0] != base[0]:
        return 'lock moved'
    if far[1] != base[1]:
        return 'far changed'
    a, b = [[r[-1] for r in seq] for _, seq in (base, near)]
    if not a or len(a) != len(b):
        return 'missing or changed roster'
    return 'count changed' if a != b else 'unchanged'


def wave(waves, cell, start, x):
    check(len(x) and all(map(math.isfinite, x)), 'invalid waveform')
    waves[cell] = x
    if cell not in NOISE:
        if cell.endswith('cut'):
            check(len(x) == 4444 and x == waves[cell[0]+'nine'][:4444], 'swept cut')
        return
    check(len(x) == 31232, 'noise length')
    if cell == 'plain':
        return
    y = waves['plain']
    amp = -.08 if cell.endswith('_inv') else .08
    check(x[:start] == y[:start] and x[start+1536:] == y[start+1536:], 'extent')
    for i in range(1536):
        phase = .73 + math.tau*(1734+120*i/1535)*i/9600
        expected = amp*min(1, i/96, (1535-i)/96)*math.cos(phase)
        check(abs(x[start+i]-y[start+i]-expected) <= 1e-12, 'sweep')


def collect(root, build, verify):
    check(not root.is_relative_to(ROOT) and not build.is_relative_to(ROOT), 'external only')
    tag = key(build)
    if not verify:
        root.mkdir(mode=0o700)
    seen, names, exposed, contrasts = set(), set(), set(), set()
    msgs, total = {}, Counter()
    for d, n in enumerate(DRAWS):
        anchor, waves, obs, draw = None, {}, {}, Counter()
        for i, cell in enumerate(CELLS):
            first = (d+i) % 2
            start = position(cell, anchor)
            noise = cell in NOISE
            m = 'null' if noise else cell
            sign = 'p' if not start else 'i' if cell.endswith('_inv') else 'r'
            arg = f'{m}_{start}-{sign}'
            path = root/f'{n}-{cell}'
            names.add(path.name)
            if not verify:
                cw49.capture(path, build, tag, n, arg, first)
            k, seed, label, arm, h, rows = json.loads((path/'row.json').read_text())
            check((k, seed, label, arm) == (tag, n, arg, first)
                  and h not in seen and h == digest(path/'wave'), 'identity')
            seen.add(h)
            wave(waves, cell, start, array('d', (path/'wave').read_bytes()))
            x = rows[0][0][2].split()
            print('pair', n, cell, start, x[2:12], 'votes', x[13], flush=True)
            truth, t = cw49.score(n, m.replace('votes', 'nine'), h, rows)
            check(msgs.setdefault((n, noise), truth) == truth, 'paired truth')
            a, b = [cw49.unpack(r, j)[1] for j, r in enumerate(rows)]
            if noise:
                if cell == 'plain':
                    check(x[2] == '1', 'no plain acquisition')
                    anchor = int(x[3])
                obs[cell] = int(x[3]), [r for r in a if r[0] == 1]
                u = cw71.exposure(a)
                t.update(u)
                t['noise'] += 1
                if u['joint']:
                    exposed.add(n)
                print('noise', dict(u), 'support', [r[6] for r in a if r[6] >= 0],
                      'rejected', t['rejected'], 'ID, attempt', t['ids_removed'], t['attempts_removed'])
                if cell.startswith('near'):
                    outcome = timing(obs, cell[4:])
                    if outcome == 'count changed':
                        contrasts.add(n)
                    print('contrast', cell, outcome, flush=True)
            else:
                cw71.signals(cell, x)
                check(not t['rejected'] and a == b, 'genuine intervention')
            peak = t.pop('rss')
            for c in (draw, total):
                c.update(t)
                c['rss'] = max(c['rss'], peak)
        print('draw', n, dict(draw), flush=True)
        check(draw['records'] == 13 and draw['noise'] == 5 and draw['positive'] == 6
              and draw['cut'] == 2 and draw['rss'] <= 65536
              and 2*draw['joint_ns'] <= 3*draw['base_ns'], 'draw gate')
    check(key(build) == tag and len(set(msgs.values())) == 4 and len(names) == 26
          and names == {p.name for p in root.iterdir()}, 'coverage')
    print('total', dict(total), 'contrasts', sorted(contrasts), 'exposed', sorted(exposed))
    return 0 if len(exposed) == len(contrasts) == 2 else 3


if __name__ == '__main__':
    check(len(sys.argv) == 4 and sys.argv[1] in ('run', 'verify'), 'usage')
    sys.exit(collect(Path(sys.argv[2]).resolve(), Path(sys.argv[3]).resolve(),
                     sys.argv[1] == 'verify'))
