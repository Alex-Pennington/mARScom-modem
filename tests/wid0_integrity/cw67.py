# SPDX-License-Identifier: GPL-3.0-or-later
"""CW67. Only two stable, complete, matched local views can propose a word."""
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
from cw60_audit import blind
import cw61
from cw61_audit import noise
import cw62
from cw62_audio import tables
from cw63_score import subtract, summarize
from cw64_audit import marker, native
from cw65 import vote
from cw65_stages import contrast
import cw66
import cw67_build

DRAWS = (26144504, 26144604)
FILES = cw66.FILES + ('cw67_build.py', 'cw67.py')


def roster():
    for j, draw in enumerate(DRAWS):
        for k, mode in enumerate(cw59.MODES):
            for i in (0, 1):
                yield draw+i, mode, (j+k+i) % 2


def samples(w, mode):
    if mode != 'nullcw':
        return cw66.samples(w, mode)
    signal = np.asarray(w['nullcw']) - np.asarray(w['null'])
    lo, hi = cw61.START, cw61.STOP
    check(signal.shape == (31232,) and not signal[:lo].any() and not signal[hi:].any(),
          'sweep extent')
    i = np.arange(lo, hi)
    ramp = np.minimum(1., np.minimum(i-lo, hi-1-i)/96.)
    reference = ramp*np.cos(.73+2*np.pi*(1734.+120.*i/31231.)*i/9600.)
    y = signal[lo:hi]
    scale = (reference@y)/(reference@reference)
    check(scale > 0 and np.max(abs(y-scale*reference)) < 1.e-12, 'sweep phase')


def proposal(row):
    """No transmitted bits, earlier native words, seed or perturbation labels."""
    lines, logs = row
    fields = lines[:-1]
    _, _, _, (times, arms, stages) = cw59.split([fields, logs], int(lines[0].split()[1]))
    x = cw59.cw05.parse(lines[2])
    views = [v for _, _, v in arms]
    hit = cw59.flag(x, times, views, stages)
    check(hit == blind(fields), 'independent flag')
    if hit:
        words = native(lines)
        check(marker(words) == x.end and len(words) == x.blocks and
              b''.join(v.to_bytes(5, 'big') for v in words)[:len(x.got)] == x.got,
              'native end')
    return x, views[0].got if hit else None


def support(row, wave, basis, pulse):
    """A rejected or absent proposal never enters the comparison."""
    x, alternative = proposal(row)
    if not (x.attempt and x.raw == 17 and x.ok and x.data >= 0):
        check(alternative is None, 'unusable observation')
        return None, None
    start = round(x.data)
    _, fits = subtract(wave, start)
    result = (start, fits, [])
    if alternative is None:
        return result, None
    word = int.from_bytes(alternative[5:10], 'big')
    (raw, adjusted), _ = contrast(wave, start, x.got, [word], basis, pulse)
    return result, (x.got, alternative, raw[0], adjusted[0])


def grade(candidate, truth):
    if candidate is None:
        return Counter()
    delivered, proposed, raw, adjusted = candidate
    good = delivered != truth and proposed == truth
    t = Counter(proposals=1, false_flags=int(not good), opportunities=int(good))
    for tag, margins in (('raw', raw), ('adjusted', adjusted)):
        choice = vote(margins)
        t[tag+'_support'] = int(choice == 1 and good)
        t[tag+'_false'] = int((choice == 1 and not good) or
                              (choice == -1 and delivered != truth))
        t[tag+'_abstain'] = int(choice == 0)
    return t


def key_for(build, binary):
    h = digest(build/'main.cpp')
    check(h == cw67_build.SOURCE and (build/'pin').read_text()
          == pin(build, cw67_build.INPUTS)+' '+h, 'build drift')
    return pin(build, FILES)+' '+h+' '+digest(binary)


def collect(root, build, binary, action):
    check(all(not x.is_relative_to(ROOT) for x in (root, build, binary)), 'external only')
    key = key_for(build, binary)
    basis, pulse = tables(binary)
    if action == 'run':
        root.mkdir(mode=0o700)
    labels = [f'{n}-{m}' for n, m, _ in roster()]
    names = {p.name for p in root.iterdir()}
    check(names == set(labels[:len(names)]), 'noncontiguous archive')
    seen, waves, messages, saved = set(), {}, {}, {}
    draw, total, evidence = Counter(), Counter(), Counter()
    for n, m, order in roster():
        p = root/f'{n}-{m}'
        if action == 'run':
            check(not p.exists(), 'concurrent row')
            cw49.capture(p, build, key, n, m, order)
        check({f.name for f in p.iterdir()} == {'wave', 'row.json'}, 'row files')
        tag, seed, mode, arm, h, rows = json.loads((p/'row.json').read_text())
        check((tag, seed, mode, arm) == (key, n, m, order) and h not in seen and
              digest(p/'wave') == h and len(rows) == 2, 'receipt')
        seen.add(h)
        w = waves.setdefault(n, {})
        w[m] = array('d', (p/'wave').read_bytes())
        samples(w, m)
        x = np.asarray(w[m])
        check(np.isfinite(x).all(), 'input')
        x.flags.writeable = False
        msg = bytes.fromhex(rows[0][0][1].split()[0])
        check(messages.setdefault(n, msg) == msg, 'truth')
        if m == 'null' and n % 2:
            cw49.cw45.common(waves[n-1]['null'], w[m], messages[n-1], msg)
        if m in cw49.cw45.SIGNALS:
            result, candidate = support(rows[0], x, basis, pulse)
            check(proposal(rows[1])[1] == (None if candidate is None else candidate[1]),
                  'guard proposal')
            ref = None
            if m in ('third', 'combined'):
                ref = np.asarray(w['nullcw'])-np.asarray(w['null'])
            stats = summarize(result, p.name, msg, ref)
            stats.update(grade(candidate, msg))
            evidence.update(stats)
            print('comparison', p.name, dict(stats), candidate and candidate[2:], flush=True)
            print('evidence', dict(evidence), flush=True)
        if m.startswith('null'):
            evidence.update(noise(rows[0][0]))
        extra = cw62.observation(rows, n, m, msg, saved)
        extra.update(cw61.exposure(rows, m, msg))
        truth, t = cw59.inspect(rows, n, m, h)
        check(truth == msg and not extra['false_flags'] and not evidence['false_flags'],
              'truth or false flag')
        check(not any(len(k) == 4 and 'W' in k and t[k] for k in t), 'wrong delivery')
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
    check(len(seen) == len(list(root.iterdir())) == 40 and len({x[:14] for x in messages.values()}) == 2
          and evidence['inputs'] == 16 and key_for(build, binary) == key, 'coverage or drift')
    check(not evidence['proposals'] and not total['flags'], 'unhandled flag')
    print('total', dict(total))
    print('summary', dict(evidence))
    failed = evidence['spurious'] or evidence['accurate'] != evidence['swept_folds']
    print('decision', 'reject predictor' if failed else 'inconclusive')
    return 3


if __name__ == '__main__':
    check(len(sys.argv) == 5 and sys.argv[1] in ('run', 'verify'), 'usage')
    sys.exit(collect(*(Path(x).resolve() for x in sys.argv[2:]), sys.argv[1]))
