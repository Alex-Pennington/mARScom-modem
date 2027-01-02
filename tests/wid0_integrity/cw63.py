# SPDX-License-Identifier: GPL-3.0-or-later
"""CW63. Frozen receiver, held-out word-two interference predictions."""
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
import cw62
from cw62_audio import tables
from cw63_score import evaluate, summarize

SEEDS = (26143404, 26143504)
FILES = cw62.FILES + ('cw62_basis.cpp', 'cw62_audio.py', 'cw63_score.py', 'cw63.py')


def roster():
    for d, seed in enumerate(SEEDS):
        for k, mode in enumerate(cw59.MODES):
            for odd in (0, 1):
                yield seed+odd, mode, (d+k+odd) % 2


def archive(root):
    names = {p.name for p in root.iterdir()}
    labels = [f'{n}-{m}' for n, m, _ in roster()]
    check(names == set(labels[:len(names)]), 'noncontiguous receipt archive')
    return len(names)


def pin_inputs(build, binary):
    check((build/'pin').read_text() == pin(build, cw62.FILES), 'CW62 changed')
    for path, value in (
            ('main.cpp', 'd79f3f27af47dd5e5c5e35caf832b0ae2fde6b56cf9c605e3e304788670700e6'),
            ('m110d/appd_walsh.h', 'c9267b52264639a3da6f1199db755a16b9401be2d0771fac34c2c1ab110af67f'),
            ('m110d/appd_rx.h', cw61.PRIOR['m110d/appd_rx.h'])):
        check(digest(build/path) == value, 'offline build inputs')
    return pin(build, FILES)+' '+digest(binary)


def decision(t):
    if (t['corrected_false_flips'] or t['corrected_false_actual'] or t['spurious']
            or t['accurate'] != t['swept_folds'] or t['corrected_supported'] != t['corrected_exposed']):
        return 'reject'
    if t['unavailable'] or not t['corrected_exposed'] or t['swept_folds'] != 16:
        return 'inconclusive'
    return 'supported on these observations only'


def collect(root, build, binary, action):
    check(all(not x.is_relative_to(ROOT) for x in (root, build, binary)), 'external only')
    key = pin_inputs(build, binary)
    basis, pulse = tables(binary)
    if action == 'run':
        root.mkdir(mode=0o700)
    count = archive(root)
    seen, waves, messages, saved = set(), {}, {}, {}
    draw, total, evidence = Counter(), Counter(), Counter()
    for j, (n, m, first) in enumerate(roster()):
        p = root/f'{n}-{m}'
        if j >= count:
            check(action != 'verify' and not p.exists(), 'missing or concurrent row')
            cw49.capture(p, build, key, n, m, first)
        stamp, seed, mode, order, h, rows = json.loads((p/'row.json').read_text())
        check((stamp, seed, mode, order) == (key, n, m, first)
              and len(rows) == 2 and h not in seen and digest(p/'wave') == h, 'receipt')
        seen.add(h)
        w = waves.setdefault(n, {})
        w[m] = array('d', (p/'wave').read_bytes())
        check(all(np.isfinite(np.asarray(w[m]))), 'nonfinite')
        cw62.samples(w, m)
        msg = bytes.fromhex(rows[0][0][1].split()[0])
        check(messages.setdefault(n, msg) == msg, 'truth')
        if m == 'null' and n % 2:
            cw49.cw45.common(waves[n-1]['null'], w['null'], messages[n-1], msg)
        # Score the saved native decision before the safety check can stop on it.
        # No measurement below can affect the input or outputs of either binary.
        if m in cw49.cw45.SIGNALS:
            x = np.asarray(w[m])
            original = x.copy()
            result = evaluate(rows[0][0], x, basis, pulse)
            check(np.array_equal(x, original), 'modified input')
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
        t.update(extra)
        draw['peak'] = max(draw['peak'], t.pop('peak'))
        draw.update(t)
        if m == 'combined' and n % 2:
            print('draw', n-1, dict(draw), flush=True)
            check(draw['pairs'] == 20 and draw['positive'] == draw['noise'] == draw['cut'] == 4,
                  'coverage')
            check(2*(draw['cw49_ns']+draw['observer_ns']) <= 3*draw['native_ns'], 'CPU')
            total['peak'] = max(total['peak'], draw.pop('peak'))
            total.update(draw)
            draw.clear()
    check(archive(root) == len(seen) == 40 and len({x[:14] for x in messages.values()}) == 2
          and evidence['inputs'] == 16 and pin_inputs(build, binary) == key, 'coverage or drift')
    print('total', dict(total))
    print('decision', decision(evidence))
    return 0 if decision(evidence).startswith('supported') else 3


if __name__ == '__main__':
    check(len(sys.argv) == 5 and sys.argv[1] in ('run', 'verify', 'resume'), 'usage')
    sys.exit(collect(*(Path(x).resolve() for x in sys.argv[2:]), sys.argv[1]))
