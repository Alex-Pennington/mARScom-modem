# SPDX-License-Identifier: GPL-3.0-or-later
"""CW64 late-word transfer. Independent draw, same paired receiver."""
from array import array
from collections import Counter
import json
from pathlib import Path
import sys

import numpy as np

from cw01_stock import ROOT, check
from cw02 import digest
from cw62_audio import tables, scores
from cw63_word import decode, encode
from cw64 import (cw49, cw59, cw61, cw62, cw63, evaluate, frame, pin_inputs,
                  samples, summarize)
from cw64_timing import bank, select, OFFSETS


def roster():
    for k, mode in enumerate(cw59.MODES):
        for odd in (0, 1):
            yield 26143804+odd, mode, (1+k+odd) % 2


def stamp(build, basis_file, word):
    files = ('cw64_audit.py', 'cw64_timing.py', 'cw64_transfer.py')
    return ' '.join([pin_inputs(build, basis_file, word)]
                    + [digest(Path(__file__).with_name(f)) for f in files])


def adjust(original, x, timing, basis, pulse, word):
    if original is None:
        return None, []
    start, first = timing
    raw, fixed, alt = original
    if len(fixed) < 3:
        return original, []
    hz, _ = scores(x, start, first, basis, pulse)
    metric, offsets = [], []
    for j in range(2, len(fixed)):
        grid = bank(x, start+5120*j, hz, pulse)
        choice = [select(grid, k) for k in (0, 1)]
        offsets.append([int(OFFSETS[i]) for i in choice])
        values = np.empty((40, 4))
        for k, i in enumerate(choice):
            values[k::2] = grid[i, k::2]
        metric.extend((grid[24], values))
    words = decode(word, metric)
    check(tuple(words[::2]) == fixed[2:], 'fixed tail drift')
    return (raw, fixed[:2]+tuple(words[1::2]), alt), offsets


def decision(e, f):
    if (cw63.decision(e) == 'reject' or f['adjusted_lost'] or f['adjusted_bad_end']
            or f['control_end'] or f['clean_bad'] or f['false_support'] or f['damaged_native']
            or f['adjusted_word'] != f['frames'] or f['correct_support'] != f['conflict']
            or f['unstable']):
        return 'reject'
    if (e['unavailable'] or e['swept_folds'] != 8 or e['bypass_folds'] != 8
            or f['clean_checked'] != 2 or f['frames'] != 8 or f['four_words'] != 8
            or f['adjusted_exact'] != 8 or not f['conflict']):
        return 'inconclusive'
    return 'supported offline only'


def archive(root):
    names = {p.name for p in root.iterdir()}
    order = [f'{n}-{m}' for n, m, _ in roster()]
    check(names == set(order[:len(names)]), 'noncontiguous prefix')
    return len(names)


def collect(root, build, basis_file, word, action):
    check(all(not v.is_relative_to(ROOT) for v in (root, build, basis_file, word)), 'external')
    key = stamp(build, basis_file, word)
    basis, pulse = tables(basis_file)
    ideal = [0, 2**40-1, 0x123456789a]+[1 << i for i in range(40)]
    check(decode(word, [np.eye(4)[encode(v, basis)] for v in ideal]) == ideal, 'bit order')
    if action == 'run':
        root.mkdir(mode=0o700)
    count = archive(root)
    seen, waves, messages, saved = set(), {}, {}, {}
    draw, frames, evidence = Counter(), Counter(), Counter()
    for j, (n, m, first) in enumerate(roster()):
        p = root/f'{n}-{m}'
        if j >= count:
            check(action != 'verify' and not p.exists(), 'missing or concurrent row')
            cw49.capture(p, build, key, n, m, first)
        tag, seed, mode, order, h, rows = json.loads((p/'row.json').read_text())
        check((tag, seed, mode, order) == (key, n, m, first)
              and len(rows) == 2 and h not in seen and digest(p/'wave') == h, 'receipt')
        seen.add(h)
        w = waves.setdefault(n, {})
        w[m] = array('d', (p/'wave').read_bytes())
        x = np.asarray(w[m])
        check(np.isfinite(x).all(), 'nonfinite')
        samples(w, m)
        lines = rows[0][0]
        timing = frame.trace(lines)
        x.flags.writeable = False
        fixed = frame.measure(x, timing, basis, pulse, word)
        trial, offsets = adjust(fixed, x, timing, basis, pulse, word)
        msg = bytes.fromhex(lines[1].split()[0])
        check(messages.setdefault(n, msg) == msg, 'truth')
        if m == 'null' and n % 2:
            cw49.cw45.common(waves[n-1]['null'], w['null'], messages[n-1], msg)
        f = frame.grade(trial, lines, msg, m, basis)
        original = frame.grade(fixed, lines, msg, m, basis)
        f['unstable'] = sum(abs(i-k) > 2 for i, k in offsets)
        if m in cw49.cw45.SIGNALS:
            f['fixed_exact'] = original['adjusted_exact']
            f['fixed_bad_end'] = original['adjusted_bad_end']
            f['fixed_lost'] = original['adjusted_lost']
            f['fixed_no_end'] = original['adjusted_no_end']
        print('transfer', p.name, offsets, dict(f), flush=True)
        for name in ('raw_end_bit', 'adjusted_end_bit'):
            f.pop(name, None)
        frames.update(f)
        if m in cw49.cw45.SIGNALS:
            result = evaluate(lines, x, basis, pulse)
            ref = None
            if m in ('third', 'combined'):
                ref = np.asarray(w['nullcw'])-np.asarray(w['null'])
            evidence.update(summarize(result, p.name, msg, ref))
            print('evidence', dict(evidence), flush=True)
        extra = cw62.observation(rows, n, m, msg, saved)
        extra.update(cw61.exposure(rows, m, msg))
        truth, t = cw59.inspect(rows, n, m, h)
        check(truth == msg and not extra['false_flags'], 'truth or false flag')
        check(not any(t[k] for k in t if len(k) == 4 and 'W' in k), 'wrong delivery')
        check(not (f['control_end'] or f['clean_bad'] or f['adjusted_bad_end']
                   or f['adjusted_lost']), 'unsafe timing observation')
        t.update(extra)
        draw['peak'] = max(draw['peak'], t.pop('peak'))
        draw.update(t)
    print('draw', dict(draw))
    print('frames', dict(frames))
    check(archive(root) == len(seen) == draw['pairs'] == 20
          and draw['positive'] == draw['noise'] == draw['cut'] == 4
          and evidence['inputs'] == 8 and stamp(build, basis_file, word) == key, 'coverage')
    check(2*(draw['cw49_ns']+draw['observer_ns']) <= 3*draw['native_ns'], 'CPU')
    verdict = decision(evidence, frames)
    print('decision', verdict)
    return 0 if verdict.startswith('supported') else 3


if __name__ == '__main__':
    check(len(sys.argv) == 6 and sys.argv[1] in ('run', 'verify', 'resume'), 'usage')
    sys.exit(collect(*(Path(x).resolve() for x in sys.argv[2:]), sys.argv[1]))
