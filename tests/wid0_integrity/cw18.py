# SPDX-License-Identifier: GPL-3.0-or-later
"""CW18. Measure local two-view activity without supplying receiver decisions."""
from array import array
from collections import Counter
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

from cw01_stock import ROOT, HERE, PINS, check
from cw02 import digest, pin, replace
import cw14
import cw15
import cw17
from cw15 import OBSERVER

FILES = cw17.FILES + ('cw18.py',)


def build(out, source):
    check(not out.exists() and not source.is_relative_to(ROOT), 'external build')
    check((source/'pin').read_text() == pin(source, cw14.c.FILES), 'observer')
    for name, sha in OBSERVER.items():
        check(digest(source/name) == sha, name)
    for path, sha in PINS.items():
        def git(*args):
            return subprocess.check_output(['git', '-C', ROOT, *args], text=True).strip()
        check(git('rev-parse', 'HEAD:'+path) == sha and not git('status', '--porcelain', '--', path), path)
    out.mkdir(mode=0o700)
    (out/'m110d').mkdir()
    h = (source/'m110d/appd_rx.h').read_text()
    hook = '            if (b+hop < int(y.size())) {'
    h = replace(h, hook, hook+"""
                if (cw18_trace)
                    std::fprintf(stderr, "%d %d %d %d\\n", n, b+hop-start, center, int(hit));""")
    anchor = '    struct Cw06Trial {'
    h = replace(h, anchor, """
    inline static thread_local bool cw18_trace = false;
    void observe18(const RxResult& x) const {
        int hits[2]{}, windows[2]{};
        auto probe = *this;
        probe.cw02_frames = 0;
        if (fs_ == 9600 && x.payload_attempted && x.bytes.size() >= 10 &&
            x.data_start_sample >= 0 && x.data_start_sample < double(y_.size()) &&
            probe.cw02_confirm(x)) {
            cw18_trace = true;
            for (int i = 0; i < 2; ++i) {
                auto signal = probe.y_;
                hits[i] = cw06_filter(signal, int(std::floor(x.data_start_sample)), 256 << i, windows[i]);
            }
            cw18_trace = false;
        }
        std::fprintf(stderr, "activity %u %d %d %d %d\\n", probe.cw02_frames,
                     hits[0], windows[0], hits[1], windows[1]);
    }
"""+anchor)
    (out/'m110d/appd_rx.h').write_text(h)
    s = (source/'main.cpp').read_text()
    i = s.index('\n        if (mode == "late"')
    j = s.index(' else if (mode != "cut"', i)
    s = s[:i]+cw15.PULSE+s[j:]
    s = replace(s, '    const auto before = thread_ns();', """
    const auto scan = thread_ns();
    receiver.observe18(stock);
    const auto before = thread_ns();
    std::fprintf(stderr, "scan %lld\\n", before-scan);""")
    (out/'main.cpp').write_text(s)
    tree = ROOT/'third_party/m110-modem/src'
    subprocess.run(['g++', '-O2', '-ffp-contract=off', '-std=c++17', '-static', '-pthread',
                    '-I'+str(out), '-I'+str(source), '-I'+str(tree), '-I'+str(HERE),
                    out/'main.cpp', '-o', out/'pair'], check=True, timeout=70)
    (out/'pin').write_text(pin(out, FILES))


def roster():
    for n in (26129304, 26129404):
        for m in cw15.MODES:
            yield n, m


def evidence(records):
    *samples, activity, cost = records
    tag, *numbers = activity.split()
    mask, a, b, c, d = map(int, numbers)
    label, nanos = cost.split()
    check(tag == 'activity' and label == 'scan' and int(nanos) > 0 and 0 <= mask < 8, 'metadata')
    views = [(a, b, None), (c, d, None)]
    for hits, size, _ in views:
        check(0 <= hits <= size and (size > 0) == (mask.bit_count() >= 2), 'confirmation')
    check(b in (2*d, 2*d-1), 'center coverage')
    length = cw17.longest(samples, views)
    return mask, length, b > 0 and 2*a >= b and 2*c >= d, int(nanos), views


def inspect(n, mode, lines, records):
    mask, length, both, nanos, views = evidence(records)
    found = length >= 8
    # The transmitted message is available only to the scorer.
    counts, x = cw15.inspect(n, mode, lines)
    check(not mask or (cw14.c.c.target(x) and x.attempt and len(x.got) >= 10), 'scope')
    if x.eom and len(x.got) >= 15 and cw14.c.c.target(x):
        check(mask == int(lines[0].split()[-1]) and
              [tuple(map(int, line.split()[:2])) for line in lines[2:4]] ==
              [v[:2] for v in views], 'shadow disagreement')
    if mode in ('third', 'marker', 'both'):
        counts['detected'] = int(found)
        counts['global_both'] = int(both)
        counts['local_only'] = int(found and not both)
        counts['marker_miss_local_only'] = int(mode != 'third' and not x.eom and found and not both)
    elif mode in ('dual', 'clean'):
        counts['false'] = int(found)
    else:
        check(not found and (mode == 'cut' or not mask), 'control detection')
    counts['scan_ns'] = nanos
    print('run', length, 'header', mask, 'hits', [v[:2] for v in views], 'global', both, flush=True)
    return counts, x


def accepted(t):
    check(t['records'] == 18, 'coverage')
    check(2*(t['extra_ns']+t['scan_ns']) <= t['base_ns'] and t['rss'] <= 65536, 'cost')
    return t['detected'] == 6 and not t['false']


def collect(out, build, verify):
    key = pin(build, FILES)
    check((build/'pin').read_text() == key, 'observer changed')
    if not verify:
        out.mkdir(mode=0o700, exist_ok=True)
    seen, messages = set(), {}
    totals, signals, rows = Counter(), {}, {}
    for n, m in roster():
        folder = out/f'{n}-{m}'
        if not verify and not folder.exists():
            with TemporaryDirectory(dir=out) as tmp:
                stage = Path(tmp)/'row'
                stage.mkdir()
                wave = stage/'wave'
                proc = subprocess.run([build/'pair', str(n), m, '01', wave], text=True,
                                      capture_output=True, timeout=20, check=True)
                row = [key, n, m, digest(wave), proc.stdout.splitlines(), proc.stderr.splitlines()]
                (stage/'row.json').write_text(json.dumps(row))
                os.rename(stage, folder)
        k, seed, exposure, sha, lines, records = json.loads((folder/'row.json').read_text())
        check((k, seed, exposure) == (key, n, m) and sha not in seen
              and digest(folder/'wave') == sha, 'identity')
        seen.add(sha)
        msg = lines[0].split()[0]
        check(messages.setdefault(n, msg) == msg and len(set(messages.values())) == len(messages),
              'payload pairing')
        if m in cw15.PRIMARY:
            samples = array('d')
            samples.frombytes((folder/'wave').read_bytes())
            signals.setdefault(n, {})[m] = samples
        print(n, m, end=' ', flush=True)
        counts, x = inspect(n, m, lines, records)
        rows.setdefault(n, {})[m] = x
        peak = max(totals['rss'], counts.pop('rss'))
        counts.pop('base_rss')
        totals.update(counts)
        totals['rss'] = peak
    for seed, waves in signals.items():
        cw15.verify_pulse(waves)
        totals['isolated'] += int(cw15.isolated(rows[seed], bytes.fromhex(messages[seed])))
    print(dict(totals), flush=True)
    return accepted(totals)


if __name__ == '__main__':
    dest = Path(sys.argv[1]).resolve()
    check(not dest.is_relative_to(ROOT), 'external data only')
    src = Path(sys.argv[2]).resolve()
    if sys.argv[3:] == ['build']:
        build(dest, src)
    else:
        check(sys.argv[3:] in ([], ['--verify']), 'arguments')
        if not collect(dest, src, bool(sys.argv[3:])):
            sys.exit(3)
