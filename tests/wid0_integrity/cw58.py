# SPDX-License-Identifier: GPL-3.0-or-later
"""CW58. Observe the frozen CW49 gate. No waveform or receiver changes."""
from array import array
from collections import Counter
from contextlib import redirect_stdout
import io
import json
from pathlib import Path
import sys

import cw29
import cw49
from cw01_stock import ROOT, check
from cw02 import digest, pin

SETS = {'local': (26142204, 26142304, 26142404, 26142504),
        'challenge': (27500004, 27500104, 27500204, 27500304)}
PINS = {
    'main.cpp': 'ca02b6bce619b98ac92fa1031a3108801d2b7319fa2f6a9000d83ca99b66540c',
    'm110d/appd_rx.h': 'c77a6d0ed7965767276bfc0464fc6b30f3a275cb23c07c33284f09181f090da6',
    'm110d/appd_walsh.h': '7b8e8fb93d380e3e8974cc33927ac902a123f31e13328794e241f18c24412e95',
}


def roster(seeds):
    for n, mode, first in cw49.roster(seeds[:2], False):
        yield 'channel', n, mode, first
    for j, n in enumerate(seeds[2:]):
        for i, mode in enumerate((*cw49.CONTROLS, 'null', 'nullcw')):
            yield 'header', n, mode, (i+j) % 2


def trigger(x, stages, logs):
    """In source order, restricted to a native end on 14 or 15 delivered bytes."""
    if x.end != 8*len(x.got):
        return 'unaligned_end'
    if len(x.got) < 15:
        return 'short'
    if not (x.attempt and cw29.cw08.c.target(x) and x.raw == 17):
        return 'header'
    if int(logs[-2].split()[1]).bit_count() < 2:
        return 'support'
    native = [v.split() for v in stages if v.startswith('0 ')]
    if len(native) <= 2:
        return 'missing'
    _, q, alt, weak, a, b, c = native[2]
    if alt != '1':
        return 'no_alternate'
    if weak != '0':
        return 'weak'
    if not float(q) >= .25:
        return 'quality'
    if min(int(a), int(b)) < 0 or a == b:
        return 'no_competing_pass'
    if int(c) != int.from_bytes(x.got[10:15], 'big'):
        return 'last_mismatch'
    return 'alignment' if cw29.flag(x, stages, logs) < 0 else 'inspect'


def conflict(x, views, stages):
    """Trigger already established a complete, competing native word 3."""
    for arm, v in enumerate(views, 1):
        if not (v.attempt and v.eom and v.end == x.end and v.raw == x.raw
                and len(v.got) == len(x.got)):
            return f'view{arm}_incomplete'
        if x.got[:10] != v.got[:10]:
            return f'view{arm}_outside'
        if x.got[10:] == v.got[10:]:
            return f'view{arm}_unchanged'
        if v.got != views[0].got:
            return 'disagree'
        words = [s.split()[4:] for s in stages if s.startswith(f'{arm} ')]
        if len(words) <= 2 or list(map(int, words[2])) != [int.from_bytes(v.got[10:], 'big')]*3:
            return f'view{arm}_unstable'
    return 'veto'


def inspect(raw, logs, truth):
    """Reconcile the first failure before using transmitter truth to score it."""
    if raw[3].startswith('prefix '):
        return Counter(no_native_end=1)
    base, j, arms, stages = cw29.cw23.split(raw[:2]+raw[3:])
    x, out = map(cw29.cw08.c.parse, raw[1:3])
    check(x.eom and len(x.got) in (14, 15), 'unexpected native extent')
    gate = trigger(x, base[4:], logs)
    check(j == (2 if gate == 'inspect' else -1) and
          cw29.flag(x, base[4:], logs) == j, 'activation disagreement')
    views = [a[2] for a in arms]
    if j == 2:
        gate = conflict(x, views, stages)
    check((gate == 'veto') == cw29.veto(x, j, arms, stages) == (not out.eom),
          'veto disagreement')
    state = cw29.cw08.c.classify(x, truth)
    result = Counter({f'{len(x.got)}_{state}_{gate}': 1})
    if j == 2:
        result['local_pair'] = 1
        both = all(v.eom and v.end == x.end and len(v.got) == len(truth)
                   and v.raw == x.raw for v in views)
        for i, v in enumerate(views, 1):
            if v.eom:
                result[f'arm{i}_bad2'] = int(v.got[5:10] != truth[5:10])
                result[f'arm{i}_bad3'] = int(v.got[10:] != truth[10:])
        if both and x.got[10:] != truth[10:] and all(v.got[10:] == truth[10:] for v in views):
            result['third_repaired'] = 1
            if x.got[5:10] != truth[5:10]:
                result['adjacent_exposure'] = 1
                result['copied_bad2'] = int(all(v.got[5:10] == x.got[5:10] for v in views))
        if both and state == 'W' and all(v.got == truth for v in views):
            result['exact_views_on_wrong'] = 1
    return result


def observe(n, m, rows, group):
    truth, reads, raw, logs, *_ = cw49.unpack(rows[0], 0)
    msg, guarded, trial, *_ = cw49.unpack(rows[1], 1)
    check(msg == truth, 'truth drift')
    t = Counter()
    if m in cw49.cw45.SIGNALS:
        states = ''.join(cw49.audit.state(v.split(), truth)
                         for v in [raw[1], raw[2], cw49.final(raw), cw49.final(trial)])
        t.update(inspect(raw, logs, truth))
        print(n, m, states, dict(t), flush=True)
    if m.startswith('null'):
        t['noise'] = 1
        t['single_reads'] = sum(v[0] == 1 for v in reads)
        t['parity_reads'] = sum(v[0] == 1 and any(cw49.cw36.cw35.parity(b) for b in v[7])
                                for v in reads)
        t['eligible'] = sum(v[6] >= 0 for v in reads)
        t['guarded_eligible'] = sum(v[6] >= 0 for v in guarded)
        t['baseline_ids'] = int(raw[1].split()[4])
        t['baseline_attempts'] = int(raw[1].split()[9])
        t['trial_ids'] = int(trial[1].split()[4])
        t['trial_attempts'] = int(trial[1].split()[9])
        print(n, m, group, dict(t), flush=True)
    return t


def validate(waves, messages, seeds):
    for seed in seeds[:2]:
        for n in (seed, seed+1):
            w = waves[n]
            check(w['partial'] == w['combined'][:26752] and w['cut'] == w['clean'][:24192],
                  'cut mismatch')
            cw49.cw45.verify_samples({m: w[m] for m in (*cw49.cw45.SIGNALS, 'null', 'nullcw')})
        cw49.cw45.common(waves[seed]['null'], waves[seed+1]['null'],
                         messages[seed, False], messages[seed+1, False])
    for seed in seeds[2:]:
        w = waves[seed]
        for p in ('l', 's'):
            check(len(w[p+'cut']) == 4444 and w[p+'cut'] == w[p+'nine'][:4444], 'header cut')
        a, b = w['null'], w['nullcw']
        check(len(a) == len(b) == 31232 and a[:13952] == b[:13952] and a[24192:] == b[24192:]
              and a != b, 'noise control')
    check(len({messages[n, n in seeds[2:]][:14] for n in seeds}) == 4, 'dependent draws')


def collect(out, build, name, verify):
    check(not out.is_relative_to(ROOT) and not build.is_relative_to(ROOT), 'external only')
    seeds = SETS[name]
    key = pin(build, cw49.FILES)
    check(key == (build/'pin').read_text() and
          all(digest(build/f) == h for f, h in PINS.items()), 'receiver drift')
    if not verify:
        out.mkdir(mode=0o700)
    expected = {f'{n}-{m}' for _, n, m, _ in roster(seeds)}
    totals = {'channel': Counter(), 'header': Counter()}
    seen, waves, messages = set(), {}, {}
    for group, n, m, first in roster(seeds):
        folder = out/f'{n}-{m}'
        if not verify:
            cw49.capture(folder, build, key, n, m, first)
        stamp, index, mode, order, h, rows = json.loads((folder/'row.json').read_text())
        check((stamp, index, mode, order) == (key, n, m, first) and
              digest(folder/'wave') == h and h not in seen, 'identity')
        seen.add(h)
        waves.setdefault(n, {})[m] = array('d', (folder/'wave').read_bytes())
        t = totals[group]
        t.update(observe(n, m, rows, group))
        # Preserve all CW49 failures. Print the offending case before aborting.
        try:
            with redirect_stdout(io.StringIO()):
                msg, stats = cw49.score(n, m, h, rows)
        except Exception:
            print('HOLD', n, m, dict(t), flush=True)
            raise
        check(msg == messages.setdefault((n, m in cw49.CONTROLS), msg), 'payload drift')
        t['rss'] = max(t['rss'], stats.pop('rss'))
        t.update(stats)
        if group == 'channel' and n == seeds[1]+1 and m == 'partial':
            check(t['joint_ns']*2 <= t['base_ns']*3, 'channel cost')
    check({f.name for f in out.iterdir()} == expected and len(seen) == 56, 'coverage')
    validate(waves, messages, seeds)
    channel, header = totals.values()
    for group, t in totals.items():
        print(group, json.dumps(dict(t), sort_keys=True), flush=True)
        check(t['joint_ns']*2 <= t['base_ns']*3 and 0 < t['rss'] <= 65536, 'resource cap')
    check(channel['signals'] == 16 and channel['noise'] == 8 and header['noise'] == 4
          and header['positive'] == 8 and header['cut'] == 4, 'controls')
    # Only the assigned draws count for each challenge. This cannot qualify a modem.
    return bool(channel['adjacent_exposure'] and header['eligible'] and
                header['guarded_eligible'] and header['ids_removed'] and header['rejected'])


if __name__ == '__main__':
    check(len(sys.argv) == 5 and sys.argv[1] in ('run', 'verify'), 'usage')
    action, name, output, receiver = sys.argv[1:]
    if not collect(Path(output).resolve(), Path(receiver).resolve(), name, action == 'verify'):
        print('INCONCLUSIVE: integrity challenge exposure incomplete')
        sys.exit(3)
