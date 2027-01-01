# SPDX-License-Identifier: GPL-3.0-or-later
"""CW35. Paired, file-only single-fixed count experiment."""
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

FILES = ('cw35.cpp', 'cw35.py', 'cw01_stock.py', 'cw02.py')
GROUPS = ((26133504, 26133604), (26133704, 26133804))
KINDS = ('single', 'nine', 'cut', 'far', 'near', 'null', 'sweep')


def instrument(rx):
    rx = replace(rx, 'struct RxOptions {', '''struct CW35Read {
    int fixed, route, raw = -1, ok = 0, veto = 0, parity = -1;
    std::vector<int> fields;
};
inline thread_local std::vector<CW35Read> cw35_log;

struct RxOptions {
    bool require_single_zero = false;''')
    line = '    bool read_preamble(RxResult& r, bool rake = false) {'
    rx = replace(rx, line, line+'''
        auto& audit = cw35_log.emplace_back(CW35Read{nfixed_, int(rake)});''')
    line = '            bool ok = count_from_bits(b, cnt);'
    rx = replace(rx, line, line+'''
            audit.fields.push_back(b);''')
    line = '        r.count_parity_ok = parity_all && !seen.empty();'
    rx = replace(rx, line, line+'''
        audit.parity = r.count_parity_ok;''')
    rx = replace(rx, '        r.wid = wid_from_bits(d);', '''        const auto original = wid_from_bits(d);
        audit.raw = d;
        audit.ok = original.checksum_ok;
        if (opt_.require_single_zero && nfixed_ == 1 && seen.size() == 1
            && seen.front().second != 0 && original.checksum_ok) {
            audit.veto = 1;
            r.payload_skip_reason = "single-fixed down-count contradicts M=1";
            return false;
        }
        r.wid = original;''')
    line = '    bool read_joint_walsh_preamble(RxResult& r) {'
    rx = replace(rx, line, line+'''
        auto& audit = cw35_log.emplace_back(CW35Read{nfixed_, 2});''')
    line = '        const auto wid = wid_from_bits(raw);'
    return replace(rx, line, line+'''
        audit.raw = raw;
        audit.ok = wid.checksum_ok;
        for (const auto& f : frames) audit.fields.push_back(count_fields[terminal-f.frame]);''')


def build(out):
    check(not out.is_relative_to(ROOT), 'outside Git only')
    path = 'third_party/m110-modem/src/m110d'
    def git(*args):
        return subprocess.check_output(['git', '-C', ROOT, *args], text=True).strip()
    check(git('rev-parse', 'HEAD:'+path) == PINS[path] and
          not git('status', '--porcelain', '--', path), 'source drift')
    out.mkdir(mode=0o700)
    (out/'m110d').mkdir()
    header = 'm110d/appd_rx.h'
    tree = ROOT/path
    (out/header).write_text(instrument((tree.parent/header).read_text()))
    subprocess.run(['g++', '-std=c++17', '-O2', '-ffp-contract=off', '-static', '-pthread',
                    '-I'+str(out), '-I'+str(tree.parent), HERE/'cw35.cpp', '-o', out/'pair'],
                   check=True, timeout=65)
    (out/'pin').write_text(pin(out, FILES))


def roster(group):
    check(group in (0, 1), 'group')
    for j, seed in enumerate(GROUPS[group]):
        for wid in (0, 1):
            for k in range(len(KINDS)):
                yield seed, wid, k, (k+wid+j) % 2


def parity(v):
    return (v >> 5) == sum(((v & mask).bit_count() % 2) << i
                           for i, mask in enumerate((7, 28, 14)))


def verify_read(token, arm):
    fixed, route, raw, ok, veto, good, *fields = map(int, token.split('/'))
    check(fixed in (1, 9) and route in (0, 1, 2) and -1 <= raw < 1024
          and all(0 <= b < 256 for b in fields), 'trace')
    valid = [b & 31 for b in fields if parity(b)]
    check(good == (-1 if route == 2 else int(bool(fields) and len(fields) == len(valid)))
          and (raw >= 0) == bool(valid), 'original count')
    check(ok == (raw >= 0 and (raw & 7) == sum(
        (((raw >> 3) & mask).bit_count() % 2) << i for i, mask in enumerate((7, 28, 112)))),
        'original checksum')
    check(veto == int(bool(arm and fixed == 1 and len(valid) == 1 and valid[0] and ok)),
          'veto drift')
    return fixed, route, raw, ok, veto, good, fields


def decode(line, truth):
    arm, shape, valid, raw, mode, votes, good, count, start, attempt, blocks, end, bit, cpu, rss, data, *reads = line.split()
    arm, valid, raw, mode, votes, good, count, attempt, blocks, end, bit, cpu, rss = map(
        int, (arm, valid, raw, mode, votes, good, count, attempt, blocks, end, bit, cpu, rss))
    start = float(start)
    check(arm in (0, 1) and 0 <= end <= attempt <= valid <= 1 and
          cpu > 0 and 0 < rss <= 65536 and math.isfinite(start) and blocks >= 0
          and (attempt or (data == '-' and not blocks)) and (bit >= 0) == bool(end), 'flags')
    trace = [verify_read(t, arm) for t in reads]
    check(not valid or (trace and any(r[2] == raw and r[3] and not r[4] for r in trace)),
          'untraced admission')
    exact = int(end and bit == 120 and data == truth)
    check(end == exact, 'wrong delivery')
    return dict(arm=arm, shape=shape, valid=valid, raw=raw, mode=mode, votes=votes,
                good=good, count=count, start=start, attempt=attempt, blocks=blocks, end=end,
                bit=bit, exact=exact, data=data, cpu=cpu, rss=rss, trace=trace)


def assess(a, b, wid, k, size):
    check([a['arm'], b['arm']] == [0, 1], 'pair')
    if k in (3, 4):
        check(a['trace'] and b['trace'] and a['trace'][0][:4] == (1, 0, 17+66*wid, 1)
              and b['trace'][0] == (*a['trace'][0][:4], 1, *a['trace'][0][5:]),
              'matched raw evidence')
        check(a['valid'] and a['votes'] == a['good'] == 1 and a['shape'] == 'single-fixed'
              and a['count'] == (31 if k == 3 else 1) and (a['start'] >= size) == (k == 3)
              and not a['end'], 'challenge')
        check(not (b['valid'] or b['attempt'] or b['end']), 'alternate admitted')
    else:
        for name in a.keys() - {'arm', 'cpu', 'rss'}:
            check(a[name] == b[name], 'changed control '+name)
        if k < 3:
            check(a['valid'] and a['raw'] == 17+66*wid and a['mode'] == wid and
                  a['shape'] == ('single-fixed' if not k else 'nine-fixed') and
                  a['exact'] == (k != 2) and (k != 2 or a['votes'] == 1),
                  'lost positive or cut end')
        else:
            check(not (a['valid'] or a['attempt'] or a['end']), 'noise')
    return a['attempt'] - b['attempt']

def run(out, group, collect):
    check(not out.is_relative_to(ROOT) and (out/'pin').read_text() == pin(out, FILES), 'build')
    if group == 1:
        run(out, 0, False)
    totals, hashes, payloads = Counter(), set(), {}
    for seed, wid, k, first in roster(group):
        path = out/f'{seed}-{wid}-{k}.json'
        if collect and not path.exists():
            with TemporaryDirectory(dir=out) as tmp:
                wave = Path(tmp)/'wave'
                proc = subprocess.run([out/'pair', *map(str, (seed, wid, k, first)), wave],
                                      capture_output=True, text=True, check=True, timeout=12)
                check(not proc.stderr and len(proc.stdout.splitlines()) == 3, 'receipt')
                x = array('d', wave.read_bytes())
                check(len(x) > 0 and all(map(math.isfinite, x)), 'wave')
                buf = Path(tmp)/'row'
                buf.write_text(json.dumps([digest(wave), len(x), *proc.stdout.splitlines()]))
                buf.rename(path)
        h, size, header, left, right = json.loads(path.read_text())
        check(h not in hashes and len(h) == 64, 'duplicate')
        hashes.add(h)
        *fields, truth = header.split()
        check(fields == list(map(str, (seed, wid, k, size))) and len(bytes.fromhex(truth)) == 15
              and payloads.setdefault(seed, truth) == truth, 'pair identity')
        pair = [decode(line, truth) for line in (left, right)]
        check(pair[0]['arm'] == first, 'order')
        a, b = pair[::1-2*first]
        saved = assess(a, b, wid, k, size)
        totals.update(rows=1, prevented_attempts=saved, empty=saved*(a['data'] == '-'),
                      stock_exact=a['exact'], trial_exact=b['exact'], noise=int(k >= 5),
                      cuts=int(k == 2), veto_reads=sum(t[4] for t in b['trace']),
                      stock_ns=a['cpu'], trial_ns=b['cpu'])
        totals['rss'] = max(totals['rss'], a['rss'], b['rss'])
    print(group, dict(totals), flush=True)
    check(len(set(payloads.values())) == 2 and totals['rows'] == 28 and
          totals['prevented_attempts'] > 0 and 2*totals['trial_ns'] <= 3*totals['stock_ns'],
          'no prevention or resource limit')


if __name__ == '__main__':
    folder = Path(sys.argv[1]).resolve()
    if sys.argv[2:] == ['build']:
        build(folder)
    else:
        check(len(sys.argv) == 4 and sys.argv[2] in ('run', 'score'), 'usage')
        run(folder, int(sys.argv[3]), sys.argv[2] == 'run')
