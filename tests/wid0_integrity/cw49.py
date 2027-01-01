# SPDX-License-Identifier: GPL-3.0-or-later
"""CW49: compare unguarded and CW36-guarded CW46 on the same waveform."""
from array import array
from collections import Counter
import json
import os
from tempfile import TemporaryDirectory
from pathlib import Path
import subprocess
import sys

from cw01_stock import ROOT, HERE, PINS, check
from cw02 import digest, pin, replace
import cw18
import cw36
import cw40
import cw45
import cw46
import cw45_audit as audit

FILES = cw46.FILES + cw36.FILES + ('cw49.py', 'cw49_controls.inc')
CONTROLS = ('lsingle', 'lnine', 'lcut', 'ssingle', 'snine', 'scut')
GROUPS = ((26139604, 26139704), (26139204, 26139304), (26139404, 26139504))


def trace_header(text):
    # The 40-bit observer cannot pack a 576-bit LONG control. Record
    # unavailable stages on LONG only. Never truncate to a short word.
    anchor = '    if (v.size() != 40) std::abort();'
    return replace(text, anchor, '    if (v.size() == 576) return -1;\n'+anchor)


def build(out, base, observer, source):
    check(not out.exists() and not out.is_relative_to(ROOT), 'external build')
    for folder, files, hashes in [
            (source, cw40.cw29.cw08.FILES, cw40.cw29.cw23.cw15.OBSERVER),
            (observer, cw18.FILES, cw40.cw29.cw19.SHADOW),
            (base, cw46.FILES, {
                'main.cpp': '6e384fdef9bd082a2979766dda99ba2d02c47b07592405a4c1cf0dbd73531d74',
                'm110d/appd_rx.h': '9b8e8fe1176111526445fb7551ac9197098c0f787dc0f1156927ffa1b25620a7'})]:
        check(not folder.is_relative_to(ROOT) and (folder/'pin').read_text() == pin(folder, files), 'pin')
        for name, sha in hashes.items():
            check(digest(folder/name) == sha, name)
    for path, sha in PINS.items():
        def git(*args):
            return subprocess.check_output(['git', '-C', ROOT, *args], text=True).strip()
        check(git('rev-parse', 'HEAD:'+path) == sha and not git('status', '--porcelain', '--', path), path)
    # Instrument the actual CW46 receiver before its accepted header is stored.
    rx = 'm110d/appd_rx.h'
    header = cw36.instrument((base/rx).read_text())
    check(header.count('audit.support < kNineMin') == 1 and
          header.index('audit.support < kNineMin') < header.index('r.wid = original;')
          and 'if (read_checked_preamble(single, rt, false))' in header
          and 'const bool first_ok = read_preamble(rt);' in header, 'read paths')
    main = (base/'main.cpp').read_text()
    main = replace(main, '#include "cw01.h"', '#include "cw01.h"\n#include "cw49_controls.inc"')
    main = replace(main, '    if (argc != 5 ||', '    if (argc != 6 ||')
    main = replace(main, '        if (mode == "null" ||', '''        if (mode == "lsingle" || mode == "lnine" || mode == "lcut" ||
            mode == "ssingle" || mode == "snine" || mode == "scut") {
            audio = cw49_audio(seed, mode, truth);
        } else {
        if (mode == "null" ||''')
    main = replace(main, '        FILE* f =', '        }\n        FILE* f =')
    main = replace(main, '    AppDRx receiver(RxOptions{});', '''    RxOptions options;
    options.require_single_zero = std::stoi(argv[5]) != 0;
    AppDRx receiver(options);''')
    main = replace(main, '    const auto mid = thread_ns();', r'''    const auto mid = thread_ns();
    std::printf("reads %d", int(options.require_single_zero));
    for (const auto& a : cw35_log) {
        std::printf(" %d/%d/%d/%d/%d/%d/%.17g", a.fixed, a.route, a.raw, a.ok,
                    a.veto, a.parity, a.support);
        for (int field : a.fields) std::printf("/%d", field);
    }
    std::puts("");''')
    check(main.count('cw46_split(') == main.count('cw29_conflict(') == 1, 'receiver path')
    out.mkdir(mode=0o700)
    (out/'m110d').mkdir()
    (out/rx).write_text(header)
    walsh = 'm110d/appd_walsh.h'
    (out/walsh).write_text(trace_header((source/walsh).read_text()))
    (out/'main.cpp').write_text(main)
    tree = ROOT/'third_party/m110-modem/src'
    subprocess.run(['g++', '-O2', '-ffp-contract=off', '-std=c++17', '-static', '-pthread',
                    '-I'+str(out), '-I'+str(observer), '-I'+str(source), '-I'+str(tree), '-I'+str(HERE),
                    out/'main.cpp', '-o', out/'pair'], check=True, timeout=80)
    (out/'pin').write_text(pin(out, FILES))


def roster(seeds, controls):
    for j, seed in enumerate(seeds):
        for k, mode in enumerate(CONTROLS if controls else cw46.MODES):
            for i in range(1 if controls else 2):
                yield seed+i, mode, (i+j+k) % 2


def capture(folder, build, key, n, m, first):
    with TemporaryDirectory(dir=folder.parent) as tmp:
        stage = Path(tmp)/'row'
        stage.mkdir()
        wave = stage/'wave'
        observations = [None, None]
        for arm in (first, 1-first):
            path = wave if arm == first else Path(tmp)/'second'
            p = subprocess.run([build/'pair', str(n), m, '10', path, str(arm)], check=True,
                               capture_output=True, text=True, timeout=45)
            observations[arm] = [p.stdout.splitlines(), p.stderr.splitlines()]
            check(digest(path) == digest(wave), 'wave drift')
        data = [key, n, m, first, digest(wave), observations]
        (stage/'row.json').write_text(json.dumps(data))
        os.rename(stage, folder)


def unpack(row, arm):
    lines, records = row
    tag, flag, *tokens = lines[0].split()
    check(tag == 'reads' and flag == str(arm), 'arm flag')
    reads = [cw36.trace(token, arm) for token in tokens]
    truth, cpu, extra, rss, peak, use, mask = lines[1].split()
    scan = int(records[-1].split()[1])
    check(records[-1].startswith('scan ') and scan > 0 and int(cpu) > 0 and int(extra) >= 0
          and 0 < int(rss) <= int(peak) <= 65536 and use == '0', 'cost')
    stock = lines[2].split()
    check(stock[4] == '0' or any(x[2] == int(stock[8]) and x[3] and not x[4] for x in reads),
          'untraced header')
    return (bytes.fromhex(truth), reads, lines[1:], records, int(cpu),
            int(cpu)+int(extra)+scan, int(peak))


def final(raw):
    return raw[5] if raw[3].startswith('prefix ') else raw[2]


def admission(a, b, noise):
    # Even a later successful retry is not allowed to replace a rejected ID.
    if a == b:
        return
    check(noise and len(b) >= len(a) > 0 and b[len(a)-1][4], 'unexpected admission change')
    for before, after in zip(a, b):
        check(before[:4]+before[5:] == after[:4]+after[5:], 'read drift')


def control(m, truth, row, reads):
    x = row[1].split()
    wid = int(m[0] == 's')
    single = m.endswith('single')
    cut = m.endswith('cut')
    check(row[1] == row[2] == final(row) and x[2] == '1' and
          x[4:9] == (['1','1','1','7','83'] if wid else ['1','0','3','7','50'])
          and x[16] == ('single-fixed' if single else 'nine-fixed'), 'genuine header')
    if single:
        check(any(r[0] == 1 and r[2] == int(x[8]) and not r[4] and r[6] >= .35
                  for r in reads), 'unsupported single')
    if cut:
        check(x[10:12] == ['0','-1'] and x[13] == '1', 'cut')
    else:
        check(x[9:12] == ['1','1','120'] and bytes.fromhex(x[17]) == truth, 'positive')


def score(n, m, h, rows):
    base, trial = [unpack(row, arm) for arm, row in enumerate(rows)]
    msg, x, a, logs, cpu, old_total, peak = base
    truth, y, b, other, _, new_total, rss = trial
    check(msg == truth and len(msg) == 15-n%2, 'paired truth')
    noise = m.startswith('null')
    admission(x, y, noise)
    counts = Counter(records=1, base_ns=cpu, baseline_ns=old_total, joint_ns=new_total,
                     rejected=sum(r[4] for r in y), rss=max(peak, rss))
    if not noise:
        check(a[1:] == b[1:] and logs[:-1] == other[:-1], 'guard changed a signal')
    if m in CONTROLS:
        control(m, msg, a, x)
        control(m, msg, b, y)
        counts['cut' if m.endswith('cut') else 'positive'] += 1
        return msg, counts
    if noise:
        u, v = a[1].split(), b[1].split()
        check(a[1] == a[2] == final(a) and b[1] == b[2] == final(b)
              and u[10] == v[10] == v[4] == v[9] == '0' and
              (x != y) == (u[4] == '1'), 'noise or substitution')
        counts['ids_removed'] += int(u[4])
        counts['attempts_removed'] += int(u[9])
    pair, gain, t = cw46.score(n, m, h, b, other)
    check(t['records'] == 1, 'accounting')
    if m in cw45.SIGNALS:
        states = ''.join(audit.state(z.split(), msg) for z in (a[1], a[2], final(a), final(b)))
        check(states[:2] == pair and states[-1] == states[-2] and
              states in ('EEEE', 'WMMM', 'MMMM', 'MEEE', 'MMEE'), 'unsafe outcome')
        check(gain == (states == 'MMEE'), 'split attribution')
        counts[states] += 1
        counts['signals'] += 1
    return msg, counts


def qualify(totals, group):
    check(totals['records'] == (40 if group else 12) and 0 < totals['rss'] <= 65536
          and 2*totals['joint_ns'] <= 3*totals['base_ns'], 'coverage or cost')
    if group:
        check(totals['signals'] == 16, 'channel coverage')
        return totals['MMEE'] > 0
    check(totals['positive'] == 8 and totals['cut'] == 4, 'genuine controls')
    return True


def collect(out, build, group, verify):
    check(group in range(3) and not out.is_relative_to(ROOT) and
          not build.is_relative_to(ROOT), 'scope')
    key = pin(build, FILES)
    check((build/'pin').read_text() == key, 'build drift')
    if not verify:
        out.mkdir(mode=0o700, exist_ok=True)
    seen, messages = set(), {}
    expected = {f'{n}-{m}' for g in range(group+1)
                for n, m, _ in roster(GROUPS[g], not g)}
    check({p.name for p in out.iterdir()} <= expected, 'unexpected input')
    for g in range(group+1):
        totals = Counter()
        waves = {}
        for n, m, first in roster(GROUPS[g], not g):
            folder = out/f'{n}-{m}'
            if not verify and g == group and not folder.exists():
                capture(folder, build, key, n, m, first)
            stamp, index, mode, order, h, rows = json.loads((folder/'row.json').read_text())
            check((stamp, index, mode, order) == (key, n, m, first) and
                  digest(folder/'wave') == h and h not in seen, 'identity')
            seen.add(h)
            print(n, m, first, flush=True)
            samples = array('d', (folder/'wave').read_bytes())
            w = waves.setdefault(n, {})
            if not g:
                if m.endswith('cut'):
                    check(len(samples) == 4444 and samples == w[m[0]+'nine'][:4444], 'header cut')
                w[m] = samples
            elif m == 'partial':
                check(samples == w['combined'][:26752], 'stressed cut')
            elif m == 'cut':
                check(samples == w['clean'][:24192], 'clean cut')
            elif m != 'other':
                w[m] = samples
            msg, t = score(n, m, h, rows)
            check(messages.setdefault(n, msg) == msg, 'message drift')
            peak = max(totals['rss'], t.pop('rss'))
            totals.update(t)
            totals['rss'] = peak
        if g:
            for w in waves.values():
                del w['clean']
                cw45.verify_samples(w)
            for n in GROUPS[g]:
                cw45.common(waves[n]['null'], waves[n+1]['null'], messages[n], messages[n+1])
        print('group', g, dict(totals), flush=True)
        check(len({msg[:14] for msg in messages.values()}) == 2*(g+1), 'dependent groups')
        if not qualify(totals, g):
            return False
    check(len(seen) == len(expected), 'missing rows')
    return True


if __name__ == '__main__':
    if sys.argv[1] == 'build':
        check(len(sys.argv) == 6, 'build args')
        build(*(Path(p).resolve() for p in sys.argv[2:]))
    else:
        check(len(sys.argv) == 5 and sys.argv[1] in ('run', 'verify'), 'usage')
        if not collect(Path(sys.argv[2]).resolve(), Path(sys.argv[3]).resolve(), int(sys.argv[4]),
                       sys.argv[1] == 'verify'):
            sys.exit(3)
