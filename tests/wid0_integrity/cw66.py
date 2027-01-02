# SPDX-License-Identifier: GPL-3.0-or-later
"""CW66. Score actual alternatives before the first unsafe delivery stops collection."""
from array import array
from collections import Counter
import json
from pathlib import Path
import sys

import numpy as np

from cw01_stock import ROOT, check
from cw02 import digest, pin
import cw64
from cw61_audit import noise
from cw63_score import summarize
from cw65 import measure, vote
from cw65_stages import alternatives, contrast
import cw66_build
import cw49
import cw59
import cw61
import cw62
from cw62_audio import tables

SEEDS = (26144104, 26144204)
FILES = cw66_build.INPUTS + ('cw63_audit.py', 'cw64.py', 'cw64_audit.py',
                             'cw65.py', 'cw65_stages.py', 'cw66.py')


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


def key_for(build, binary):
    h = digest(build/'main.cpp')
    check(h == cw66_build.SOURCE and (build/'pin').read_text()
          == pin(build, cw66_build.INPUTS)+' '+h, 'CW66 drift')
    return pin(build, FILES)+' '+h+' '+digest(binary)


def samples(w, mode):
    if mode != 'dip':
        return cw64.samples(w, mode)
    y, a, z = w['dip'], w['dual'], w['null']
    lo, hi = cw61.START, cw61.STOP
    check(len(y) == 31232 and y != a and y[:lo] == a[:lo] and y[hi:] == a[hi:], 'dip extent')
    for j in range(lo, hi):
        ramp = min(1., (j-lo)/96., (hi-1-j)/96.)
        expected = (10**(-.4)-1)*ramp*(a[j]-z[j])
        check(abs(y[j]-a[j]-expected) < 1e-12, 'dip depth')


def compare(row, wave, basis, pulse):
    """No truth in scoring. Each different second word gets one vote per input."""
    result, native, t, local = measure(row, wave, basis, pulse)
    if result is None or not t['native_end']:
        return result, None, t, []
    lines = row[0]
    x = cw59.cw05.parse(lines[2])
    if not (x.acq and cw59.cw05.target(x) and x.end == len(native)*8
            and len(native) >= 10 and x.blocks > 0):
        t['excluded'] += 1
        return result, None, t, []
    rec = cw62.recovery(lines)
    check(rec and rec[-1][-1] == int.from_bytes(native[5:10], 'big'), 'native word')
    early = alternatives(rec[-1])
    completed = {int.from_bytes(v[5:10], 'big'): (raw, adj) for v, raw, adj in local}
    options = sorted(set(early) | set(completed))
    pairs = []
    if options:
        (raw, adj), _ = contrast(wave, result[0], native, options, basis, pulse)
        for w, a, b in zip(options, raw, adj):
            if w in completed:
                check(completed[w] == (a, b), 'completed view drift')
            source = 'both' if w in completed and w in early else 'local' if w in completed else 'early'
            pairs.append((source, w, a, b))
    return result, native, t, pairs


def grade(native, pairs, truth):
    """Apply whole-payload truth only after computing both blind scores."""
    t = Counter(comparisons=len(pairs))
    if native is None:
        check(not pairs, 'missing native')
        return t
    exact = native == truth
    outside = native[:5]+native[10:] == truth[:5]+truth[10:]
    t['wrong_word_only'] = int(outside and not exact)
    t['damaged_elsewhere'] = int(not outside)
    for source, word, raw, adjusted in pairs:
        correct = outside and word == int.from_bytes(truth[5:10], 'big')
        check(not (correct and exact), 'not a distinct alternative')
        t[source] += 1
        if correct:
            t['opportunities'] += 1
            t[source+'_correct'] += 1
        for tag, d in (('raw', raw), ('adjusted', adjusted)):
            v = vote(d)
            if not v:
                t[tag+'_abstain'] += 1
            elif (v == 1 and correct) or (v == -1 and exact):
                t[tag+'_alternative' if v == 1 else tag+'_native'] += 1
            else:
                t[tag+'_false'] += 1
    return t


def decision(t):
    # A correct alternative to a wrong native delivery can only appear at a stop.
    check(not t['opportunities'], 'missed stop')
    if (t['adjusted_false'] or t['spurious'] or t['accurate'] != t['swept_folds']):
        return 'reject'
    return 'inconclusive'


def collect(root, build, binary, action):
    check(all(not x.is_relative_to(ROOT) for x in (root, build, binary)), 'external only')
    key = key_for(build, binary)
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
        x = np.asarray(w[m])
        check(np.isfinite(x).all(), 'nonfinite')
        samples(w, m)
        msg = bytes.fromhex(rows[0][0][1].split()[0])
        check(messages.setdefault(n, msg) == msg, 'truth')
        if m == 'null' and n % 2:
            cw49.cw45.common(waves[n-1]['null'], w['null'], messages[n-1], msg)
        original = x.copy()
        lines = rows[0][0]
        if m in cw49.cw45.SIGNALS:
            result, native, t, pairs = compare(rows[0], x, basis, pulse)
            ref = None
            if m in ('third', 'combined'):
                ref = np.asarray(w['nullcw'])-np.asarray(w['null'])
            t.update(summarize(result, p.name, msg, ref))
            t.update(grade(native, pairs, msg))
            evidence.update(t)
            print('comparison', p.name, dict(t), [(s, r, a) for s, _, r, a in pairs], flush=True)
            print('evidence', dict(evidence), flush=True)
        if m.startswith('null'):
            evidence.update(noise(lines))
        check(np.array_equal(x, original), 'modified input')
        extra = cw62.observation(rows, n, m, msg, saved)
        extra.update(cw61.exposure(rows, m, msg))
        truth, t = cw59.inspect(rows, n, m, h)
        check(truth == msg and not extra['false_flags'], 'truth or false flag')
        check(not any(t[k] for k in t if len(k) == 4 and 'W' in k), 'wrong delivery')
        check(not evidence['adjusted_false'], 'false preference')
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
          and evidence['inputs'] == 16 and key_for(build, binary) == key, 'coverage or drift')
    print('total', dict(total))
    print('summary', dict(evidence))
    print('decision', decision(evidence))
    return 3


if __name__ == '__main__':
    check(len(sys.argv) == 5 and sys.argv[1] in ('run', 'verify'), 'usage')
    sys.exit(collect(*(Path(x).resolve() for x in sys.argv[2:]), sys.argv[1]))
