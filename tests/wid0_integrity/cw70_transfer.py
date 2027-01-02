# SPDX-License-Identifier: GPL-3.0-or-later
"""CW70. Fresh second-word repair controls. Score withholding only in shadow."""
from array import array
from collections import Counter
import json
import math
from pathlib import Path
import sys

from cw01_stock import ROOT, check
from cw02 import digest, pin
import cw49
import cw59
import cw61
import cw62
from cw66_recount import cost, outcome
import cw69
from cw62_audio import tables
from cw65_audit import windows
from cw67_hold import transition
from cw70_shadow import assess
import cw70_transfer_build as builder

DRAWS = (26146104, 26146204)
COMMON = ('clean', 'cut', 'other', 'null', 'nullcw', 'dual')
ORDER = COMMON + tuple(m+db for m in ('dip', 'partial', 'third', 'combined', 'second')
                       for db in ('4', '6'))
A, B, C = 13952, 19072, 24192


def roster():
    for d, seed in enumerate(DRAWS):
        for j, label in enumerate(ORDER):
            for i in (0, 1):
                yield seed+i, label, (d+j+i) % 2


def key(build, binary):
    files = ('cw70_transfer.py', 'cw70_shadow.py', 'cw67_hold.py', 'cw67_audit.py')
    return builder.key(build)+' '+pin(build, files)+' '+digest(binary)


def samples(w, label):
    if label in COMMON:
        return cw69.samples(w, label)
    mode, db = label[:-1], int(label[-1])
    y, a, z, swept = w[label], w['dual'], w['null'], w['nullcw']
    size = 26752 if mode == 'partial' else 31232
    check(len(y) == size and all(map(math.isfinite, y))
          and y[:A] == a[:A] and y[C:] == a[C:size], 'extent')
    for start, loss, single in ((A, db, 'second'), (B, 7, 'third')):
        for i in range(start, start+5120):
            ramp = min(1., (i-start)/96., (start+5119-i)/96.)
            delta = (10**(-loss/20.)-1.)*ramp*(a[i]-z[i])
            if mode in (single, 'combined', 'partial'):
                delta += swept[i]-z[i]
            check(abs(y[i]-a[i]-delta) < 1e-12, 'fade or sweep')
    if db == 6:
        partner = w[mode+'4']
        check(y[:A] == partner[:A] and y[B:] == partner[B:]
              and y[A:B] != partner[A:B], 'unmatched depth')
    if mode == 'combined':
        check(y[:26752] == w['partial'+str(db)] and y[B:] == w['third'+str(db)][B:],
              'cut or third twin')
    if mode == 'second':
        check(y[:B] == w['combined'+str(db)][:B] and y[B:] == w['dip'+str(db)][B:],
              'second twin')


def run(root, build, binary, times, verify):
    check(all(not p.is_relative_to(ROOT) for p in (root, build, binary, times))
          and not times.is_relative_to(root) and not root.is_relative_to(times), 'external')
    tag = key(build, binary)
    basis, pulse = tables(binary)
    if not verify:
        root.mkdir(mode=0o700)
        times.mkdir(mode=0o700)
    names = {p.name for p in root.iterdir()}
    expected = [f'{n}-{m}' for n, m, _ in roster()]
    check(names == set(expected[:len(names)]) and (names or not verify), 'prefix')
    waves, messages, seen = {}, {}, set()
    total, draw = Counter(), Counter()
    for j, (n, label, first) in enumerate(roster(), 1):
        folder = root/f'{n}-{label}'
        if not verify:
            check(not folder.exists(), 'concurrent capture')
            cw49.capture(folder, build, tag, n, label, first)
        check({p.name for p in folder.iterdir()} == {'row.json', 'wave'}, 'pair files')
        stamp, seed, mode, arm, h, rows = json.loads((folder/'row.json').read_text())
        check((stamp, seed, mode, arm) == (tag, n, label, first) and len(rows) == 2
              and h not in seen and digest(folder/'wave') == h, 'receipt')
        seen.add(h)
        w = waves.setdefault(n, {})
        w[label] = array('d', (folder/'wave').read_bytes())
        samples(w, label)
        msg = bytes.fromhex(rows[0][0][1].split()[0])
        check(messages.setdefault(n, msg) == msg, 'payload')
        if n % 2 and label == 'null':
            cw49.cw45.common(waves[n-1][label], w[label], messages[n-1], msg)
        m = label if label in COMMON else label[:-1]
        held, ns, kept = assess(folder, times, tag, rows, basis, pulse, verify)
        state = outcome(rows, msg, m)
        cpu, peak = cost(rows, False)
        r, s = [cw62.recovery(lines) for lines, _ in rows]
        check(m.startswith('null') or r == s, 'trace drift')
        matched = windows(rows[0][0])['matched'] == 2
        for lines, _ in rows:
            lines.pop()
        scoring = 'third' if m == 'second' else m
        t = cw69.evidence(rows, n, m, msg)
        t['shadow_'+transition(state, held)] += 1
        t['robust'] = int(held and kept == 37)
        if r and state[0] == 'E' and matched and t['second_complete']:
            ref = int.from_bytes(msg[5:10], 'big')
            t['repair'] = int(r[-1][0] != ref == r[-1][-1])
        t['score_ns'] = ns
        t.update(pairs=1, native_ns=int(rows[0][0][1].split()[1]), trial_ns=cpu+ns)
        t[state] += 1
        for counts in (total, draw):
            counts.update(t)
            counts['peak'] = max(counts['peak'], peak)
        print('pair', j, n, label, state, dict(t), flush=True)
        check(not held or state[-1] == 'W', 'shadow loss')
        check(not cw61.exposure(rows, scoring, msg)['false_flags'], 'false flag')
        truth, stats = cw59.inspect(rows, n, scoring, h)
        check(truth == msg and cpu == stats['cw49_ns']+stats['observer_ns']
              and peak == stats['peak'] <= 65536, 'receipt or resources')
        if j % 32 == 0:
            print('draw', n-1, dict(draw), flush=True)
            check(draw['pairs'] == 32 and
                  2*draw['trial_ns'] <= 3*draw['native_ns'], 'cost or coverage')
            draw.clear()
    check(len(seen) == len(list(root.iterdir())) == 64 and key(build, binary) == tag and
          len({m[:14] for m in messages.values()}) == 2, 'coverage')
    check({p.name for p in times.iterdir()} == {n+'.json' for n in expected}, 'score rows')
    print('total', dict(total))
    return 0 if total['repair'] else 3


if __name__ == '__main__':
    check(len(sys.argv) == 6 and sys.argv[1] in ('run', 'verify'), 'usage')
    sys.exit(run(*(Path(p).resolve() for p in sys.argv[2:]), verify=sys.argv[1] == 'verify'))
