# SPDX-License-Identifier: GPL-3.0-or-later
"""CW36. Check the known zero count's chip correlation before single-fixed admission."""
from array import array
from collections import Counter
import json
import math
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

from cw01_stock import check, ROOT, HERE, PINS
from cw02 import digest, pin, replace
import cw35

FILES = cw35.FILES + ('cw36.py',)
SELECTED = (26133604, 1, 5, 1)
EXPECTED = '20c61badf60aa712117118579c811669886d90f38137668a0e39b26b7cd1540a'
GROUPS = ((), (26133904, 26134004), (26134104, 26134204))


def instrument(rx):
    rx = cw35.instrument(rx)
    rx = replace(rx, '    std::vector<int> fields;', '''    std::vector<int> fields;
    double support = -1;''')
    rx = replace(rx, '''        if (opt_.require_single_zero && nfixed_ == 1 && seen.size() == 1
            && seen.front().second != 0 && original.checksum_ok) {''',
                 '''        if (nfixed_ == 1 && seen.size() == 1 && original.checksum_ok) {
            const int zeros[kCountSyms] = {};
            const auto chips = walsh_section(kCountPN, zeros, kCountSyms, restart_);
            audit.support = corr_at(spos(seen.front().first + kWalshLen), chips);
        }
        if (opt_.require_single_zero && audit.support >= 0 &&
            (seen.front().second != 0 || audit.support < kNineMin)) {''')
    return replace(rx, 'single-fixed down-count contradicts M=1',
                   'single-fixed down-count lacks M=1 support')


def build(out):
    check(not out.is_relative_to(ROOT), 'outside Git only')
    path = 'third_party/m110-modem/src/m110d'
    def git(*args):
        return subprocess.check_output(['git', '-C', ROOT, *args], text=True).strip()
    check(git('rev-parse', 'HEAD:'+path) == PINS[path] and
          not git('status', '--porcelain', '--', path), 'source drift')
    out.mkdir(mode=0o700)
    (out/'m110d').mkdir()
    tree = ROOT/path
    (out/'m110d/appd_rx.h').write_text(instrument((tree/'appd_rx.h').read_text()))
    src = replace((HERE/'cw35.cpp').read_text(), 'seed > 26133804', 'seed > 26134204')
    src = replace(src, '        for (int c : a.fields)',
                  '        std::printf("/%.17g", a.support);\n        for (int c : a.fields)')
    (out/'probe.cpp').write_text(src)
    subprocess.run(['g++', '-std=c++17', '-O2', '-ffp-contract=off', '-static', '-pthread',
                    '-I'+str(out), '-I'+str(tree.parent), out/'probe.cpp', '-o', out/'pair'],
                   check=True, timeout=65)
    (out/'pin').write_text(pin(out, FILES))


def roster(group):
    check(group in range(3), 'group')
    if not group:
        yield SELECTED
    for j, seed in enumerate(GROUPS[group]):
        for wid in (0, 1):
            for i, kind in enumerate((0, 1, 2, 5, 6)):
                yield seed, wid, kind, (i+wid+j) % 2


def trace(token, arm):
    fixed, route, raw, ok, veto, good, q, *fields = token.split('/')
    q = float(q)
    # Check the underlying fields independently using the stock read validator.
    f, r, d, valid, _, parity, counts = cw35.verify_read(
        '/'.join([fixed, route, raw, ok, '0', good, *fields]), 0)
    seen = [b & 31 for b in counts if cw35.parity(b)]
    eligible = f == 1 and len(seen) == 1 and valid
    check(0 <= q <= 1.00000000001 if eligible else q == -1, 'measurement')
    reject = bool(arm and eligible and (seen[0] != 0 or q < .35))
    check(veto == str(int(reject)), 'action')
    return f, r, d, valid, reject, parity, q, counts


def outcome(line, truth, arm):
    x = line.split()
    check(int(x[0]) == arm and int(x[13]) > 0 and 0 < int(x[14]) <= 65536, 'resources')
    reads = [trace(t, arm) for t in x[16:]]
    valid, raw, mode, votes, parity, count = map(int, x[2:8])
    attempt, blocks, end, bit = map(int, x[9:13])
    check(0 <= end <= attempt <= valid <= 1 and blocks >= 0 and math.isfinite(float(x[8]))
          and (attempt or (blocks == 0 and x[15] == '-')) and (bit >= 0) == bool(end), 'flags')
    check(not valid or any(t[2] == raw and t[3] and not t[4] for t in reads), 'untraced ID')
    check(not end or (bit == 120 and truth == x[15]), 'wrong delivery')
    return x, reads, valid, attempt, end


def assess(pair, truth, wid, k, selected):
    x, reads, valid, attempt, end = outcome(pair[0], truth, 0)
    y, trial, accept, tried, delivered = outcome(pair[1], truth, 1)
    if k < 3:
        check(x[1:13] == y[1:13] and x[15:] == y[15:], 'changed control')
        check(valid and int(x[3]) == 17+66*wid and int(x[4]) == wid and
              x[1] == ('single-fixed' if k == 0 else 'nine-fixed') and
              (k != 2 or x[5] == '1') and end == (k != 2), 'signal or cut')
    else:
        check(not (accept or tried or delivered or end), 'noise')
        if valid:
            check(len(trial) >= len(reads) > 0 and trial[len(reads)-1][4], 'no intervention')
            for a, b in zip(reads, trial):
                check(a[:4]+a[5:] == b[:4]+b[5:], 'different reads before action')
    if selected:
        check(valid and x[3] == '205' and x[7] == '0' and not attempt and
              len(reads) == 2 and reads[0][-1] == [4] and reads[1][-1] == [0], 'selection')
    return valid-accept, attempt-tried, end, [t[6] for t in reads if t[6] >= 0]


def advance(stats, group):
    return (stats['rows'] == (20 if group else 1) and stats['removed'] > 0 and
            2*stats['trial_ns'] <= 3*stats['stock_ns'])


def run(out, group, collect):
    check(group in range(3) and not out.is_relative_to(ROOT)
          and (out/'pin').read_text() == pin(out, FILES), 'group or build')
    used = set()
    for g in range(group+1):
        totals = Counter()
        support, payloads = [], {}
        for s, w, k, first in roster(g):
            path = out/f'{s}-{w}-{k}.json'
            if g == group and collect and not path.exists():
                with TemporaryDirectory(dir=out) as tmp:
                    wave = Path(tmp)/'wave'
                    proc = subprocess.run([out/'pair', *map(str, (s, w, k, first)), wave],
                                          capture_output=True, text=True, check=True, timeout=12)
                    check(not proc.stderr and len(proc.stdout.splitlines()) == 3, 'receipt')
                    x = array('d', wave.read_bytes())
                    check(len(x) and all(map(math.isfinite, x)), 'wave')
                    buf = Path(tmp)/'row'
                    buf.write_text(json.dumps([digest(wave), len(x), *proc.stdout.splitlines()]))
                    buf.rename(path)
            h, size, header, *lines = json.loads(path.read_text())
            check(len(lines) == 2 and len(h) == 64 and h not in used and (g or h == EXPECTED),
                  'hash or pairing')
            used.add(h)
            *fields, truth = header.split()
            check(fields == list(map(str, (s, w, k, size))) and len(bytes.fromhex(truth)) == 15
                  and payloads.setdefault(s, truth) == truth, 'identity')
            a, b = lines[::1-2*first]
            removed, avoided, exact, q = assess((a, b), truth, w, k, not g)
            support.extend((k, z) for z in q)
            totals.update(rows=1, removed=removed, avoided=avoided, exact=exact,
                          cuts=int(k == 2), noise=int(k >= 5),
                          stock_ns=int(a.split()[13]), trial_ns=int(b.split()[13]))
            totals['rss'] = max(totals['rss'], int(a.split()[14]), int(b.split()[14]))
        check(not g or len(set(payloads.values())) == 2, 'independent payloads')
        print(g, dict(totals), support, flush=True)
        check(advance(totals, g), 'independent prevention or CPU condition failed')


if __name__ == '__main__':
    folder = Path(sys.argv[1]).resolve()
    if sys.argv[2:] == ['build']:
        build(folder)
    else:
        check(len(sys.argv) == 4 and sys.argv[2] in ('run', 'score'), 'usage')
        run(folder, int(sys.argv[3]), sys.argv[2] == 'run')
