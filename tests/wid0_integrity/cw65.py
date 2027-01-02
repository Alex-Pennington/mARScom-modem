# SPDX-License-Identifier: GPL-3.0-or-later
"""CW65. Blind support for competing completed second words. No reconstruction."""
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
from cw62_audio import encode, scores, margins
from cw63_score import EPS, subtract, summarize
import cw49
import cw59
import cw61
import cw62
from cw62_audio import tables

SEEDS = (26143904, 26144004)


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


def key_for(build, binary, word):
    return cw64.pin_inputs(build, binary, word)+' '+pin(build, ('cw65.py',))


def comparable(x, y, times, arm):
    """Count each matched complete alternative, even if the other window missed."""
    return (arm in (1, 2) and len(x.got) >= 10 and x.blocks > 0
            and all(v.acq and cw59.cw05.target(v) and v.raw == 17 and v.attempt and v.eom
                    and v.end == 8*len(v.got) for v in (x, y))
            and x.blocks == y.blocks and x.end == y.end and times[0] == times[arm]
            and times[3] == times[3+arm] == 0
            and x.got[:5]+x.got[10:] == y.got[:5]+y.got[10:])


def vote(delta):
    check(len(delta) == 2 and np.isfinite(delta).all(), 'invalid margins')
    return 1 if min(delta) > EPS else -1 if max(delta) < -EPS else 0


def measure(row, wave, basis, pulse):
    """Read only the receiver fields. No truth, seed or channel input to preferences."""
    lines, logs = row
    x = cw59.cw05.parse(lines[2])
    if not (x.attempt and x.raw == 17 and x.ok and x.data >= 0):
        return None, None, Counter(), []
    start = round(x.data)
    filtered, fits = subtract(wave, start)
    _, _, _, (times, arms, _) = cw59.split([lines[:-1], logs], 0)
    t = Counter(native_end=int(x.eom))
    choices = set()
    for i, (_, _, y) in enumerate(arms, 1):
        t['local_ends'] += int(y.eom)
        if comparable(x, y, times, i):
            t['matched_views'] += 1
            if x.got != y.got:
                choices.add(y.got)
                t['dissenting_views'] += 1
    pairs = []
    if choices:
        first = int.from_bytes(x.got[:5], 'big')
        native = encode(int.from_bytes(x.got[5:10], 'big'), basis)
        raw, adjusted = [scores(z, start, first, basis, pulse) for z in (wave, filtered)]
        check(raw[0] == adjusted[0], 'carrier')
        for other in sorted(choices):
            local = encode(int.from_bytes(other[5:10], 'big'), basis)
            pairs.append((other, margins(raw[1], native, local), margins(adjusted[1], native, local)))
    return (start, fits, []), x.got, t, pairs


def grade(native, pairs, msg):
    t = Counter(conflicts=len(pairs), conflict_inputs=int(bool(pairs)))
    for other, raw, adjusted in pairs:
        for tag, delta in (('raw', raw), ('adjusted', adjusted)):
            choice = vote(delta)
            winner = other if choice == 1 else native
            suffix = 'abstain' if not choice else 'right' if winner == msg else 'false'
            t[tag+'_'+suffix] += 1
            t[tag+'_local'] += int(choice == 1)
    return t


def decision(t):
    if (t['adjusted_false'] or t['spurious'] or t['accurate'] != t['swept_folds']):
        return 'reject'
    if (t['unavailable'] or t['swept_folds'] != 16 or t['bypass_folds'] != 16
            or not t['conflicts'] or t['adjusted_right'] != t['conflicts']):
        return 'inconclusive'
    return 'supported offline only'


def collect(root, build, binary, word, action):
    check(all(not x.is_relative_to(ROOT) for x in (root, build, binary, word)), 'external only')
    key = key_for(build, binary, word)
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
        cw64.samples(w, m)
        msg = bytes.fromhex(rows[0][0][1].split()[0])
        check(messages.setdefault(n, msg) == msg, 'truth')
        if m == 'null' and n % 2:
            cw49.cw45.common(waves[n-1]['null'], w['null'], messages[n-1], msg)
        original = x.copy()
        lines = rows[0][0]
        if m in cw49.cw45.SIGNALS:
            result, native, t, pairs = measure(rows[0], x, basis, pulse)
            ref = None
            if m in ('third', 'combined'):
                ref = np.asarray(w['nullcw'])-np.asarray(w['null'])
            t.update(summarize(result, p.name, msg, ref))
            t.update(grade(native, pairs, msg))
            evidence.update(t)
            print('comparison', p.name, dict(t), [(r, a) for _, r, a in pairs], flush=True)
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
          and evidence['inputs'] == 16 and key_for(build, binary, word) == key, 'coverage or drift')
    print('total', dict(total))
    print('summary', dict(evidence))
    print('decision', decision(evidence))
    return 0 if decision(evidence).startswith('supported') else 3


if __name__ == '__main__':
    check(len(sys.argv) == 6 and sys.argv[1] in ('run', 'verify'), 'usage')
    sys.exit(collect(*(Path(x).resolve() for x in sys.argv[2:]), sys.argv[1]))
