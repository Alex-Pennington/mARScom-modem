# SPDX-License-Identifier: GPL-3.0-or-later
"""Analyze a withholding rule in shadow. Never alter a delivery or resume a stop."""
from array import array
from collections import Counter
import json
from pathlib import Path
import sys
import time

import numpy as np

from cw01_stock import ROOT, check
from cw02 import digest
import cw49
import cw59
import cw61
from cw61_audit import noise
import cw62
from cw62_audio import encode, margins, scores, tables
from cw63_score import subtract, summarize
from cw65 import vote
from cw66_recount import cost, outcome
import cw67


def roster():
    for j, base in enumerate((26144704, 26144804)):
        for k, mode in enumerate(cw59.MODES):
            for i in ((1, 0) if mode == 'combined' else (0, 1)):
                yield base+i, mode, (j+k+i) % 2


def decide(row, wave, basis, pulse):
    """Consult only the guarded arm, with no comparison to transmitted truth."""
    lines, _ = row
    final = cw49.final(lines[1:])
    if final != lines[2] or final.split()[10] != '1':
        return False, None
    x, other = cw67.proposal(row)
    if other is None:
        return False, None
    start = round(x.data)
    adjusted, _ = subtract(wave, start)
    _, energy = scores(adjusted, start, int.from_bytes(x.got[:5], 'big'), basis, pulse)
    words = [encode(int.from_bytes(v[5:10], 'big'), basis) for v in (x.got, other)]
    delta = margins(energy, *words)
    return vote(delta) == 1, delta


def transition(state, hold):
    check(len(state) == 4 and set(state) <= set('MEW'), 'state')
    check(not hold or state[-1] != 'M', 'holding an absent delivery')
    return state[-1]+('M' if hold else state[-1])


def measure(folder, row, wave, basis, pulse, name, identity, verify):
    start = time.thread_time_ns()
    hold, delta = decide(row, wave, basis, pulse)
    ns = time.thread_time_ns()-start
    path = folder/(name+'.json')
    if not verify:
        with path.open('x') as f:
            json.dump([identity, hold, delta, ns], f)
    saved, bit, values, cpu = json.loads(path.read_text())
    check(identity == saved and bit is hold and (list(delta) if delta else None) == values
          and type(cpu) is int and cpu > 0, 'conditional cost receipt')
    return hold, delta, cpu


def run(root, build, binary, times, action):
    check(all(not p.is_relative_to(ROOT) for p in (root, build, binary, times)), 'external')
    check(root != times and root not in times.parents and times not in root.parents, 'folders')
    saved = action.startswith('saved')
    verify = action.endswith('verify')
    pin = cw67.key_for(build, binary)
    tag = pin+' '+digest(Path(__file__))
    order = list(cw67.roster())[:19] if saved else list(roster())
    if not verify:
        if not saved:
            root.mkdir(mode=0o700)
        times.mkdir(mode=0o700)
    if verify or saved:
        names = {p.name for p in root.iterdir()}
        check(names and names == {f'{n}-{m}' for n, m, _ in order[:len(names)]}
              and (not saved or len(names) == 19), 'noncontiguous evidence')
    basis, pulse = tables(binary)
    seen, messages, waves, history = set(), {}, {}, {}
    total, draw = Counter(), Counter()
    for j, (n, m, first) in enumerate(order, 1):
        p = root/f'{n}-{m}'
        if not (saved or verify):
            check(not p.exists(), 'concurrent capture')
            cw49.capture(p, build, tag, n, m, first)
        check({f.name for f in p.iterdir()} == {'wave', 'row.json'}, 'files')
        stamp, seed, mode, arm, h, rows = json.loads((p/'row.json').read_text())
        check((stamp, seed, mode, arm) == (pin if saved else tag, n, m, first)
              and len(rows) == 2 and h not in seen and digest(p/'wave') == h, 'pair')
        seen.add(h)
        w = waves.setdefault(n, {})
        w[m] = array('d', (p/'wave').read_bytes())
        cw67.samples(w, m)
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
    check(not saved and len(seen) == len(list(root.iterdir())) == len(list(times.iterdir())) == 40
          and len({m[:14] for m in messages.values()}) == 2 and pin == cw67.key_for(build, binary),
          'coverage')
    print('no fresh wrong exposure' if not total['WM'] else 'review')
    return 3


if __name__ == '__main__':
    check(len(sys.argv) == 6 and sys.argv[1] in ('saved', 'saved-verify', 'run', 'verify'), 'usage')
    sys.exit(run(*(Path(x).resolve() for x in sys.argv[2:]), sys.argv[1]))
