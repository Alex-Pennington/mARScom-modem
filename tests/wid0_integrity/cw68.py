# SPDX-License-Identifier: GPL-3.0-or-later
"""CW68. Measure false holds on matched native repairs without changing deliveries."""
from array import array
from collections import Counter
import json
from pathlib import Path
import sys

import numpy as np

from cw01_stock import ROOT, check
from cw02 import digest, pin
import cw49
import cw59
import cw61
from cw61_audit import noise
import cw62
from cw62_audio import tables
from cw63_score import summarize
from cw64_audit import marker, native
from cw65_audit import windows
from cw66_recount import cost, outcome
import cw67
from cw67_hold import measure, transition
import cw68_build

FILES = cw67.FILES + ('cw65_audit.py', 'cw66_recount.py', 'cw67_hold.py',
                      'cw68_build.py', 'cw68.py')


def roster():
    for j, base in enumerate((26144904, 26145004)):
        for k, mode in enumerate(cw59.MODES):
            for i in ((1, 0) if mode == 'combined' else (0, 1)):
                yield base+i, mode, (j+k+i) % 2


def key_for(build, binary):
    h = digest(build/'main.cpp')
    check(h == cw68_build.SOURCE and (build/'pin').read_text()
          == pin(build, cw68_build.INPUTS)+' '+h, 'build drift')
    return pin(build, FILES)+' '+h+' '+digest(binary)


def repaired(words, truth, matched):
    """Post-decision labels only. Equal error counts do not imply equal words."""
    first, second, last = words
    check(last == truth and all(0 <= x < 2**40 for x in words), 'word mismatch')
    competing = first != second
    repair = competing and first != truth
    return Counter(exact_stress=1, contested=int(competing), repaired=int(repair),
                   matched_repair=int(repair and matched == 2))


def exposure(lines, msg, state):
    if state[0] != 'E':
        return Counter()
    header = cw59.cw05.parse(lines[2])
    final = native(lines)
    check(header.raw == 17 and header.eom and header.got == msg and
          len(final) == header.blocks and marker(final) == header.end == 8*len(msg)
          and b''.join(v.to_bytes(5, 'big') for v in final)[:len(msg)] == msg, 'end')
    r = cw62.recovery(lines)
    check(r is not None, 'missing repair trace')
    return repaired(r[-1], int.from_bytes(msg[5:10], 'big'), windows(lines)['matched'])


def run(root, build, binary, times, action):
    check(all(not p.is_relative_to(ROOT) for p in (root, build, binary, times)), 'external')
    check(root != times and root not in times.parents and times not in root.parents, 'folders')
    verify = action == 'verify'
    tag = key_for(build, binary)
    order = list(roster())
    if not verify:
        root.mkdir(mode=0o700)
        times.mkdir(mode=0o700)
    else:
        names = {p.name for p in root.iterdir()}
        check(names and names == {f'{n}-{m}' for n, m, _ in order[:len(names)]}
              and {p.name for p in times.iterdir()} == {n+'.json' for n in names},
              'noncontiguous evidence')
    basis, pulse = tables(binary)
    exposed_draws = set()
    seen, messages, waves, history = set(), {}, {}, {}
    total, draw = Counter(), Counter()
    for j, (n, m, first) in enumerate(order, 1):
        p = root/f'{n}-{m}'
        if not verify:
            check(not p.exists(), 'concurrent capture')
            cw49.capture(p, build, tag, n, m, first)
        check({f.name for f in p.iterdir()} == {'wave', 'row.json'}, 'files')
        stamp, seed, mode, arm, h, rows = json.loads((p/'row.json').read_text())
        check((stamp, seed, mode, arm) == (tag, n, m, first)
              and len(rows) == 2 and h not in seen and digest(p/'wave') == h, 'pair')
        seen.add(h)
        w = waves.setdefault(n, {})
        w[m] = array('d', (p/'wave').read_bytes())
        (cw62 if m == 'dip' else cw67).samples(w, m)
        x = np.asarray(w[m])
        x.flags.writeable = False
        check(np.isfinite(x).all(), 'samples')
        hold, delta, cpu = measure(times, rows[1], x, basis, pulse, p.name,
                                   [tag, digest(p/'row.json')], verify)
        msg = bytes.fromhex(rows[0][0][1].split()[0])
        check(messages.setdefault(n, msg) == msg, 'payload')
        if m == 'null' and n % 2:
            cw49.cw45.common(waves[n-1][m], w[m], messages[n-1], msg)
        state = outcome(rows, msg, m)
        pair = transition(state, hold)
        diagnostics = Counter()
        if m in cw49.cw45.SIGNALS:
            labels = exposure(rows[0][0], msg, state)
            diagnostics.update(labels)
            if labels['matched_repair']:
                exposed_draws.add(n-n%2)
                diagnostics[f'repair_{len(msg)}'] += 1
                print('matched repair', n, m, len(msg), pair, flush=True)
            result, candidate = cw67.support(rows[0], x, basis, pulse)
            ref = None
            if m in ('third', 'combined'):
                ref = np.asarray(w['nullcw'])-np.asarray(w['null'])
            diagnostics.update(summarize(result, p.name, msg, ref))
            diagnostics.update(cw67.grade(candidate, msg))
            match = rows[1][0][2] == cw49.final(rows[1][0][1:])
            expected = candidate[3] if candidate and match else None
            check(expected == delta and hold == bool(expected and min(expected) > 1e-12),
                  'guarded decision disagrees with independent scoring')
        else:
            check(delta is None, 'control activation')
            if m.startswith('null'):
                diagnostics.update(noise(rows[0][0]))
        base = int(rows[0][0][1].split()[1])
        guarded, peak = cost(rows, False)
        t = Counter(pairs=1, native_ns=base, guarded_ns=guarded, conditional_ns=cpu,
                    stress=int(m in cw49.cw45.SIGNALS))
        t.update(diagnostics)
        t[state] += 1
        t[pair] += 1
        for counter in (draw, total):
            counter.update(t)
            counter['peak'] = max(peak, counter['peak'])
        print('decision', j, n, m, state, pair, delta, flush=True)
        print('cumulative', dict(total), flush=True)
        extra = cw62.observation(rows, n, m, msg, history)
        extra.update(cw61.exposure(rows, m, msg))
        check(not extra['false_flags'] and not diagnostics['false_flags'] and pair != 'EM',
              'false flag or lost exact')
        if j % 20 == 0 or 'W' in state:
            check(len(list(root.iterdir())) == len(list(times.iterdir())) == j or
                  (verify and j % 20 == 0 and 'W' not in state), 'coverage after stop')
        truth, _ = cw59.inspect(rows, n, m, h)
        check(truth == msg and 'W' not in state, 'unsafe original')
        if j % 20 == 0:
            print('draw', dict(draw), flush=True)
            check(draw['stress'] == 8 and draw['pairs'] == 20, 'draw')
            check(2*(draw['guarded_ns']+draw['conditional_ns']) <= 3*draw['native_ns'], 'CPU')
            draw.clear()
    check(len(seen) == len(list(root.iterdir())) == len(list(times.iterdir())) == 40
          and len({m[:14] for m in messages.values()}) == 2 and tag == key_for(build, binary),
          'coverage')
    print('matched repairs', total['matched_repair'], 'draws', len(exposed_draws))
    return 0 if exposed_draws else 3


if __name__ == '__main__':
    check(len(sys.argv) == 6 and sys.argv[1] in ('run', 'verify'), 'usage')
    sys.exit(run(*(Path(x).resolve() for x in sys.argv[2:]), sys.argv[1]))
