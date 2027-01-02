# SPDX-License-Identifier: GPL-3.0-or-later
"""CW64. Shifted interference, saved scores, whole messages and controls."""
from array import array
from collections import Counter
import json
from pathlib import Path
import sys

import numpy as np

from cw01_stock import ROOT, check
from cw02 import digest, pin
import cw63
import cw64_build
import cw64_frame as frame
from cw63_word import decode, encode
import cw49
import cw59
import cw61
import cw62
from cw62_audio import tables
from cw63_score import evaluate, summarize

SEEDS = (26143604, 26143704)
FILES = cw64_build.INPUTS + ('cw64_frame.py', 'cw64.py')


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


def pin_inputs(build, binary, word):
    h = digest(build/'main.cpp')
    check(h == 'b7dee9ff4744b0a91a57a3e4f29c0cc13efb3bd463103a55669abee54e3180b1'
          and (build/'pin').read_text() == pin(build, cw64_build.INPUTS)+' '+h, 'CW64 drift')
    return ' '.join((pin(build, FILES), h, digest(binary), digest(word)))


def samples(w, m):
    if m != 'nullcw':
        return cw62.samples(w, m)
    # Check the new phase law against the noise pair, not against the fitted parameters.
    delta = np.asarray(w[m])-np.asarray(w['null'])
    check(delta.shape == (31232,), 'noise extent')
    lo, hi = cw61.START, cw61.STOP
    check(not delta[:lo].any() and not delta[hi:].any(), 'sweep outside word')
    i = np.arange(lo, hi)
    ramp = np.minimum(1., np.minimum(i-lo, hi-1-i)/96.)
    ref = ramp*np.cos(2.92+2*np.pi*(1734.+120.*i/31231.)*i/9600.)
    y = delta[lo:hi]
    scale = (ref@y)/(ref@ref)
    check(scale > 0 and np.max(abs(y-scale*ref)) < 1.e-12, 'shifted reference')


def decision(e, f):
    if (cw63.decision(e) == 'reject' or f['adjusted_lost'] or f['adjusted_bad_end']
            or f['control_end'] or f['clean_bad'] or f['false_support'] or f['damaged_native']
            or f['adjusted_word'] != f['frames'] or f['correct_support'] != f['conflict']):
        return 'reject'
    if (e['unavailable'] or e['swept_folds'] != 16 or e['bypass_folds'] != 16
            or f['clean_checked'] != 4 or f['frames'] != 16 or f['four_words'] != 16
            or f['adjusted_exact'] != 16 or not f['conflict']):
        return 'inconclusive'
    return 'supported offline only'


def collect(root, build, binary, word, action):
    check(all(not x.is_relative_to(ROOT) for x in (root, build, binary, word)), 'external only')
    key = pin_inputs(build, binary, word)
    basis, pulse = tables(binary)
    ideal = [0, 2**40-1, 0x123456789a]+[1 << i for i in range(40)]
    check(decode(word, [np.eye(4)[encode(v, basis)] for v in ideal]) == ideal, 'ideal words')
    frames = Counter()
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
        x = np.asarray(w[m])
        check(np.isfinite(x).all(), 'nonfinite')
        samples(w, m)
        msg = bytes.fromhex(rows[0][0][1].split()[0])
        check(messages.setdefault(n, msg) == msg, 'truth')
        if m == 'null' and n % 2:
            cw49.cw45.common(waves[n-1]['null'], w['null'], messages[n-1], msg)
        original = x.copy()
        lines = rows[0][0]
        result = frame.measure(x, frame.trace(lines), basis, pulse, word)
        f = frame.grade(result, lines, msg, m, basis)
        print('frame', p.name, dict(f), flush=True)
        for name in ('raw_end_bit', 'adjusted_end_bit'):
            f.pop(name, None)
        frames.update(f)
        # Score the saved native decision before the safety check can stop on it.
        # No measurement below can affect the input or outputs of either binary.
        if m in cw49.cw45.SIGNALS:
            result = evaluate(rows[0][0], x, basis, pulse)
            ref = None
            if m in ('third', 'combined'):
                ref = np.asarray(w['nullcw'])-np.asarray(w['null'])
            evidence.update(summarize(result, p.name, msg, ref))
            print('evidence', dict(evidence), flush=True)
        check(np.array_equal(x, original), 'modified input')
        extra = cw62.observation(rows, n, m, msg, saved)
        extra.update(cw61.exposure(rows, m, msg))
        truth, t = cw59.inspect(rows, n, m, h)
        check(truth == msg and not extra['false_flags'], 'truth or false flag')
        check(not any(t[k] for k in t if len(k) == 4 and 'W' in k), 'wrong delivery')
        check(not (f['control_end'] or f['clean_bad'] or f['adjusted_bad_end']
                   or f['adjusted_lost']), 'unsafe corrected frame')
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
          and evidence['inputs'] == 16 and pin_inputs(build, binary, word) == key, 'coverage or drift')
    print('total', dict(total))
    print('frames', dict(frames))
    print('decision', decision(evidence, frames))
    return 0 if decision(evidence, frames).startswith('supported') else 3


if __name__ == '__main__':
    check(len(sys.argv) == 6 and sys.argv[1] in ('run', 'verify', 'resume'), 'usage')
    sys.exit(collect(*(Path(x).resolve() for x in sys.argv[2:]), sys.argv[1]))
