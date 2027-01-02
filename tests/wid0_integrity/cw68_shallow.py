# SPDX-License-Identifier: GPL-3.0-or-later
"""CW68. Fresh 4 dB negative controls for the frozen withholding rule."""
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
from cw66_recount import cost, outcome
import cw67
from cw67_hold import measure, transition
from cw68 import exposure, FILES
import cw68_shallow_build as generator


def roster():
    for draw, seed in enumerate((26145104, 26145204)):
        for index, mode in enumerate(cw59.MODES):
            first = int(mode == 'combined')
            for offset in (first, 1-first):
                yield seed+offset, mode, (draw+index+offset) % 2


def key(build, binary):
    h = digest(build/'main.cpp')
    check(h == generator.SOURCE and (build/'pin').read_text()
          == pin(build, generator.INPUTS)+' '+h, 'shallow build drift')
    files = FILES + ('cw68_shallow_build.py', 'cw68_shallow.py')
    return pin(build, files)+' '+h+' '+digest(binary)


def assess(rows, m, msg, x, waves, basis, pulse, name, delta):
    if m not in cw49.cw45.SIGNALS:
        check(delta is None, 'control activation')
        return noise(rows[0][0]) if m.startswith('null') else Counter()
    result, candidate = cw67.support(rows[0], x, basis, pulse)
    ref = None
    if m in ('third', 'combined'):
        ref = np.asarray(waves['nullcw'])-np.asarray(waves['null'])
    t = summarize(result, name, msg, ref)
    t.update(cw67.grade(candidate, msg))
    guarded = rows[1][0]
    eligible = candidate and guarded[2] == cw49.final(guarded[1:])
    check(delta == (candidate[3] if eligible else None), 'margin mismatch')
    t.update(exposure(rows[0][0], msg, outcome(rows, msg, m)))
    return t


def collect(root, build, binary, times, verify):
    check(all(not p.is_relative_to(ROOT) for p in (root, build, binary, times))
          and not root.is_relative_to(times) and not times.is_relative_to(root), 'paths')
    tag = key(build, binary)
    basis, pulse = tables(binary)
    if verify:
        names = {p.name for p in root.iterdir()}
        expected = [f'{n}-{m}' for n, m, _ in roster()]
        check(names and names == set(expected[:len(names)]) and
              {f.name for f in times.iterdir()} == {s+'.json' for s in names}, 'prefix')
    else:
        root.mkdir(mode=0o700)
        times.mkdir(mode=0o700)
    waves, messages, history = {}, {}, {}
    seen, draws, totals, draw = set(), set(), Counter(), Counter()
    for j, (n, m, arm) in enumerate(roster(), 1):
        path = root/f'{n}-{m}'
        if not verify:
            check(not path.exists(), 'concurrent capture')
            cw49.capture(path, build, tag, n, m, arm)
        receipt = path/'row.json'
        saved, seed, mode, first, h, rows = json.loads(receipt.read_text())
        check({p.name for p in path.iterdir()} == {'row.json', 'wave'} and
              (saved, seed, mode, first) == (tag, n, m, arm) and len(rows) == 2 and
              h == digest(path/'wave') and h not in seen, 'pair identity')
        seen.add(h)
        w = waves.setdefault(n, {})
        w[m] = array('d', (path/'wave').read_bytes())
        (cw59 if m == 'dip' else cw67).samples(w, m)
        x = np.asarray(w[m])
        x.flags.writeable = False
        check(np.isfinite(x).all(), 'wave')
        held, delta, cpu = measure(times, rows[1], x, basis, pulse, path.name,
                                   [tag, digest(receipt)], verify)
        msg = bytes.fromhex(rows[0][0][1].split()[0])
        check(messages.setdefault(n, msg) == msg, 'truth drift')
        if n % 2 and m == 'null':
            cw49.cw45.common(waves[n-1][m], w[m], messages[n-1], msg)
        state = outcome(rows, msg, m)
        shadow = transition(state, held)
        t = assess(rows, m, msg, x, w, basis, pulse, path.name, delta)
        if t['matched_repair']:
            draws.add(n-n%2)
            t[f'repair_{len(msg)}'] += 1
            print('matched repair', n, m, len(msg), shadow, flush=True)
        guard, peak = cost(rows, False)
        t.update(pairs=1, native_ns=int(rows[0][0][1].split()[1]),
                 guarded_ns=guard, conditional_ns=cpu)
        t[state] += 1
        t[shadow] += 1
        draw.update(t)
        totals.update(t)
        totals['peak'] = max(peak, totals['peak'])
        print('decision', j, n, m, state, shadow, delta, dict(t), flush=True)
        cw62.observation(rows, n, m, msg, history)
        flags = cw61.exposure(rows, m, msg)
        check(not flags['false_flags'] and not t['false_flags'] and shadow != 'EM'
              and held == bool(delta and min(delta) > 1e-12), 'false hold or flag')
        if 'W' in state:
            check(len(list(root.iterdir())) == len(list(times.iterdir())) == j, 'past stop')
        truth, _ = cw59.inspect(rows, n, m, h)
        check(truth == msg and 'W' not in state, 'unsafe original')
        if j % 20 == 0:
            print('draw', dict(draw), flush=True)
            check(draw['pairs'] == 20 and draw['inputs'] == 8, 'draw')
            check(2*(draw['guarded_ns']+draw['conditional_ns']) <= 3*draw['native_ns'], 'CPU')
            draw.clear()
    check(len(seen) == len(list(root.iterdir())) == len(list(times.iterdir())) == 40
          and len({m[:14] for m in messages.values()}) == 2 and key(build, binary) == tag,
          'coverage')
    print('totals', dict(totals), 'exposed draws', len(draws))
    return 0 if draws else 3


if __name__ == '__main__':
    check(len(sys.argv) == 6 and sys.argv[1] in ('run', 'verify'), 'usage')
    sys.exit(collect(*(Path(x).resolve() for x in sys.argv[2:]), sys.argv[1] == 'verify'))
