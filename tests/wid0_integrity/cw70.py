# SPDX-License-Identifier: GPL-3.0-or-later
"""CW70. Contrast native ends across a one dB third-word difference on paired draws."""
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
import cw70_build

DRAWS = (26145904, 26146004)
COMMON = ('clean', 'cut', 'other', 'null', 'nullcw', 'dual')
ORDER = COMMON + tuple(m+db for m in ('dip', 'partial', 'third', 'second', 'combined')
                       for db in ('8', '7'))
A, B, C = 13952, 19072, 24192


def roster():
    for d, seed in enumerate(DRAWS):
        for j, label in enumerate(ORDER):
            for i in (0, 1):
                yield seed+i, label, (d+j+i) % 2


def key(build):
    return cw70_build.key(build)+' '+pin(build, ('cw70.py',))


def samples(w, label):
    if label in COMMON:
        return cw69.samples(w, label)
    mode, db = label[:-1], int(label[-1])
    y, a, z = w[label], w['dual'], w['null']
    size = 26752 if mode == 'partial' else 31232
    check(len(y) == size and all(map(math.isfinite, y))
          and y[:A] == a[:A] and y[C:] == a[C:size], 'extent')
    if mode == 'dip':
        for start, loss in ((A, 6), (B, db)):
            for i in range(start, start+5120):
                g = min(1., (i-start)/96., (start+5119-i)/96.)
                delta = (10**(-loss/20.)-1.)*g*(a[i]-z[i])
                check(abs((y[i]-a[i])-delta) < 1e-12, 'signal dip')
    else:
        # Reuse the full CW69 additive and cut checks with depth-specific partners.
        same = {k: w[k] for k in COMMON}
        same.update({k[:-1]: v for k, v in w.items() if k.endswith(str(db))})
        cw69.samples(same, mode)
    if db == 7:
        deep = w[mode+'8']
        check(y[:B] == deep[:B] and y[C:] == deep[C:] and y[B:C] != deep[B:C],
              'depth scope')
        for i in range(B, C):
            g = min(1., (i-B)/96., (C-1-i)/96.)
            expected = (10**(-.35)-10**(-.4))*g*(a[i]-z[i])
            check(abs(y[i]-deep[i]-expected) < 1e-12, 'depth contrast')


def contrast(states, label, state, joint):
    check(label not in states, 'cell reused')
    states[label] = state
    if label in COMMON or label.startswith('partial') or label.endswith('8'):
        return Counter()
    old = states[label[:-1]+'8']
    return Counter({old[0]+'_'+state[0]: 1, 'contrasts': 1,
                    'admitted_joint': int(old[0] == 'M' and state[0] == 'W' and joint)})


def run(root, build, verify):
    check(all(not p.is_relative_to(ROOT) for p in (root, build)), 'external only')
    tag = key(build)
    if not verify:
        root.mkdir(mode=0o700)
    names = {p.name for p in root.iterdir()}
    expected = [f'{n}-{m}' for n, m, _ in roster()]
    check(names == set(expected[:len(names)]) and (names or not verify), 'prefix')
    waves, messages, states, seen = {}, {}, {}, set()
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
        state = outcome(rows, msg, m)
        cpu, peak = cost(rows, False)
        r, s = [cw62.recovery(lines) for lines, _ in rows]
        check(m.startswith('null') or r == s, 'trace drift')
        for lines, _ in rows:
            lines.pop()
        scoring = 'third' if m == 'second' else m
        t = cw69.evidence(rows, n, m, msg)
        t.update(contrast(states.setdefault(n, {}), label, state, t['both_damaged']))
        t.update(pairs=1, native_ns=int(rows[0][0][1].split()[1]), trial_ns=cpu)
        t[state] += 1
        for counts in (total, draw):
            counts.update(t)
            counts['peak'] = max(counts['peak'], peak)
        print('pair', j, n, label, state, dict(t), flush=True)
        check(not cw61.exposure(rows, scoring, msg)['false_flags'], 'false flag')
        truth, stats = cw59.inspect(rows, n, scoring, h)
        check(truth == msg and cpu == stats['cw49_ns']+stats['observer_ns']
              and peak == stats['peak'] <= 65536, 'receipt or resources')
        if j % 32 == 0:
            print('draw', n-1, dict(draw), flush=True)
            check(draw['pairs'] == 32 and draw['contrasts'] == 8 and
                  2*draw['trial_ns'] <= 3*draw['native_ns'], 'cost or coverage')
            draw.clear()
    check(len(seen) == len(list(root.iterdir())) == 64 and key(build) == tag and
          len({m[:14] for m in messages.values()}) == 2, 'coverage')
    print('total', dict(total))
    return 0 if total['admitted_joint'] else 3


if __name__ == '__main__':
    check(len(sys.argv) == 4 and sys.argv[1] in ('run', 'verify'), 'usage')
    sys.exit(run(Path(sys.argv[2]).resolve(), Path(sys.argv[3]).resolve(), sys.argv[1] == 'verify'))
