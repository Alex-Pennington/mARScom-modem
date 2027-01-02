# SPDX-License-Identifier: GPL-3.0-or-later
"""CW69. Audit correlated payload errors under independently switched sweeps."""
from array import array
from collections import Counter
import json
import math
from pathlib import Path
import sys

from cw01_stock import ROOT, check
from cw02 import digest, pin
import cw49
import cw58
import cw59
import cw61
from cw61_audit import noise
import cw62
from cw64_audit import marker, native
from cw66_recount import cost, outcome
import cw69_build

MODES = ('clean', 'cut', 'other', 'null', 'nullcw', 'dual', 'dip',
         'partial', 'third', 'second', 'combined')
CELLS = ('dip', 'second', 'third', 'combined')
DRAWS = (26145504, 26145604)
FILES = cw69_build.INPUTS + ('cw64_audit.py', 'cw66_recount.py', 'cw69.py')
A, B, C = 13952, 19072, 24192


def roster(draws=DRAWS):
    for j, draw in enumerate(draws):
        for k, mode in enumerate(MODES):
            for odd in (0, 1):
                yield draw+odd, mode, (j+k+odd) % 2


def key(build):
    h = digest(build/'main.cpp')
    check(h == cw69_build.SOURCE and (build/'pin').read_text() ==
          pin(build, cw69_build.INPUTS)+' '+h, 'generator drift')
    return pin(build, FILES)+' '+h


def template(i):
    start, f, phase = (A, 1734, .73) if i < B else (B, 1638, 2.92)
    edge = min(1., (i-start)/96., (start+5119-i)/96.)
    return edge*math.cos(phase+math.tau*(f+120.*i/31231.)*i/9600.)


def samples(w, m):
    if m not in ('nullcw', 'second', 'third', 'combined', 'partial'):
        return cw59.samples(w, m)
    y = w[m]
    n = 26752 if m == 'partial' else 31232
    check(len(y) == n and all(map(math.isfinite, y)), 'wave')
    if m == 'nullcw':
        z = w['null']
        j = max(range(A, C), key=lambda i: abs(template(i)))
        gain = (y[j]-z[j])/template(j)
        check(gain > 0 and z[:A] == y[:A] and z[C:] == y[C:] and
              all(abs(y[i]-z[i]-gain*template(i)) < 1e-12 for i in range(A, C)),
              'sweep shape')
        return
    lo, hi = (B if m == 'third' else A), (B if m == 'second' else C)
    d, z, swept = w['dip'], w['null'], w['nullcw']
    check(y[:lo] == d[:lo] and y[hi:] == d[hi:n] and
          all(abs((y[i]-d[i])-(swept[i]-z[i])) < 1e-12 for i in range(lo, hi)),
          'contrast')
    if m == 'combined':
        check(y[:B] == w['second'][:B] and y[B:] == w['third'][B:] and
              y[:26752] == w['partial'], 'factorial or cut mismatch')


def damage(truth, got):
    check(len(got) == len(truth) and len(truth) in (14, 15), 'length')
    return tuple(sum((a ^ b).bit_count() for a, b in zip(got[j:j+5], truth[j:j+5]))
                 for j in (0, 5, 10))


def evidence(rows, n, m, message):
    """Check the actual CW40 veto before classifying any shadow as a repair."""
    t = Counter()
    if m.startswith('null'):
        return noise(rows[0][0])
    if m not in CELLS and m != 'dual':
        return t
    original, _, _, (times, views, _) = cw59.split(rows[0], 0)
    _, _, raw, logs, *_ = cw49.unpack(original, 0)
    t.update(cw58.inspect(raw, logs, message))
    x = cw59.cw05.parse(raw[1])
    if not x.eom:
        return t
    words = native(rows[0][0])
    check(x.raw == 17 and cw59.cw05.target(x) and x.acq and
          x.end == 8*len(message) == marker(words) and x.blocks == len(words) and
          b''.join(u.to_bytes(5, 'big') for u in words)[:len(message)] == x.got, 'native end')
    errors = damage(message, x.got)
    t['both_damaged'] = int(bool(errors[1] and errors[2]))
    t['no_third_pair'] = int(not t['local_pair'])
    t['second_complete'] = int(all(v.eom for _, _, v in views))
    t['second_unsafe'] = sum(int(v.eom and v.got != message) for _, _, v in views)
    check(t['copied_bad2'] <= t['adjacent_exposure'] <= t['both_damaged'], 'copy labels')
    print('end', n, m, x.end, times[0], errors, flush=True)
    return t


def run(root, build, verify):
    check(all(not p.is_relative_to(ROOT) for p in (root, build)), 'external only')
    tag = key(build)
    if not verify:
        root.mkdir(mode=0o700)
    expected = [f'{n}-{m}' for n, m, _ in roster()]
    names = {p.name for p in root.iterdir()}
    check(names == set(expected[:len(names)]) and (names or not verify), 'prefix')
    waves, messages, seen = {}, {}, set()
    total, draw = Counter(), Counter()
    for j, (n, m, arm) in enumerate(roster(), 1):
        p = root/f'{n}-{m}'
        if not verify:
            check(not p.exists(), 'concurrent capture')
            cw49.capture(p, build, tag, n, m, arm)
        check({v.name for v in p.iterdir()} == {'row.json', 'wave'}, 'pair files')
        stamp, seed, mode, first, h, rows = json.loads((p/'row.json').read_text())
        check((stamp, seed, mode, first) == (tag, n, m, arm) and len(rows) == 2
              and h not in seen and digest(p/'wave') == h, 'identity')
        seen.add(h)
        w = waves.setdefault(n, {})
        w[m] = array('d', (p/'wave').read_bytes())
        samples(w, m)
        msg = bytes.fromhex(rows[0][0][1].split()[0])
        check(messages.setdefault(n, msg) == msg, 'payload drift')
        if n % 2 and m == 'null':
            cw49.cw45.common(waves[n-1][m], w[m], messages[n-1], msg)
        state = outcome(rows, msg, m)
        trial, peak = cost(rows, False)
        r, s = [cw62.recovery(lines) for lines, _ in rows]
        check(m.startswith('null') or r == s, 'changed trace')
        for lines, _ in rows:
            lines.pop()
        scoring = 'third' if m == 'second' else m
        t = evidence(rows, n, m, msg)
        t.update(pairs=1, native_ns=int(rows[0][0][1].split()[1]), trial_ns=trial)
        t[state] += 1
        for counts in (total, draw):
            counts.update(t)
            counts['peak'] = max(peak, counts['peak'])
        print('pair', j, n, m, state, dict(t), flush=True)
        if r and m in CELLS:
            print('word2', n, m, r[:6], cw62.change(r[-1], int.from_bytes(msg[5:10], 'big')),
                  flush=True)
        check(not cw61.exposure(rows, scoring, msg)['false_flags'], 'false flag')
        truth, stats = cw59.inspect(rows, n, scoring, h)
        check(msg == truth and trial == stats['cw49_ns']+stats['observer_ns'] and
              peak == stats['peak'] <= 65536, 'receipt or resources')
        if j % 22 == 0:
            print('draw', n-1, dict(draw), flush=True)
            check(draw['pairs'] == 22 and 2*draw['trial_ns'] <= 3*draw['native_ns'], 'cost')
            draw.clear()
    check(len(seen) == len(list(root.iterdir())) == 44 and key(build) == tag and
          len({m[:14] for m in messages.values()}) == 2, 'coverage')
    print('total', dict(total))
    return 0 if total['adjacent_exposure'] else 3


if __name__ == '__main__':
    check(len(sys.argv) == 4 and sys.argv[1] in ('run', 'verify'), 'usage')
    sys.exit(run(Path(sys.argv[2]).resolve(), Path(sys.argv[3]).resolve(), sys.argv[1] == 'verify'))
