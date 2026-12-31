# SPDX-License-Identifier: GPL-3.0-or-later
"""Same-buffer stock receiver and passive WID confirmation readout."""
import json
import sys
from collections import Counter
from pathlib import Path

import cw02
from cw01_stock import HERE, ROOT, check
from cw02 import replace

BASE = 26125500
SELECTED = 26125137
MODES = {'one': (0, 1), 'three': (0, 1), 'us': (1, 0), 'other': (1, 1), 'null': None}
SOURCES = cw02.SOURCES + ('id01.py', 'id01.inc', 'cw02.py', 'cw01_stock.py')


def source(s, out):
    # CW02's fixture builder has put its gate in a temporary receiver header.
    # Drop its sole early return before compiling. No filter and no fallback.
    tmp = out/'m110d/appd_rx.h'
    tmp.write_text(replace(tmp.read_text(),
                           'if (cw02_filter && !cw02_confirm(r)) return r;',
                           'if (cw02_filter) (void)cw02_confirm(r);'))
    s = replace(s, 'burst(const std::string& payload, int wid) {',
                'burst(const std::string& payload, int wid, int kLongInterleaver, int kPreambleFrames) {')
    s = replace(s, 'burst(truth, mode == "other" || mode == "othercw")',
                'burst(truth, mode == "other" || mode == "us", mode == "us" ? 0 : 1, mode == "one" ? 1 : 3)')
    s = replace(s, 'mode == "clean" ? tx',
                f'mode != "null" && seed < {BASE+2} ? tx')
    mark = '    for (char arm : order) {'
    check(s.count(mark) == 1, 'arm loop')
    return s.split(mark)[0] + mark + '\n' + (HERE/'id01.inc').read_text()


def roster(base):
    check(base == BASE, 'roster')
    yield SELECTED, 'null', '10'
    for i in range(4):
        for j, mode in enumerate(MODES):
            yield base+i, mode, '10' if (i+j) % 2 else '01'


def fields(tag, line):
    xs = line.split()
    check(len(xs) == 21 and xs[0] == tag, 'arm')
    cpu, rss, mask, raw, votes, parity, seen, defined, skipped, start = map(int, xs[1:11])
    x = cw02.fields(xs[11:])
    _, valid, w, il, k, attempt = x[:6]
    check(cpu > 0 and rss > 0 and min(votes, seen) >= 0 and 0 <= mask <= 7, 'counters')
    check(not mask or (tag == '1' and x[:5] == (1, 1, 0, 1, 7)), 'mask')
    check(parity in (0, 1) and start in (0, 1), 'flags')
    if valid:
        check(0 <= raw < 1024 and (w, il, k) ==
              (raw >> 6, (raw >> 4) & 3, 9 if raw & 8 else 7), 'tuple')
        check(all((raw & m).bit_count() % 2 == 0 for m in (0x384, 0xe2, 0x39)), 'checksum')
    check(defined == int(valid and w < 14 and (w, il) != (0, 0)), 'table')
    check(skipped == int(start and valid and k == 7 and not defined), 'skip')
    check(not attempt or (defined and k == 7 and start), 'attempt')
    return cpu, rss, mask, (raw, votes, parity, seen, defined, skipped, start), x


def audit(rows):
    waves, truth, summary = set(), {}, {}
    for key, row in zip(roster(BASE), rows, strict=True):
        seed, mode, order, sha, lines = row
        check((seed, mode, order) == key and len(lines) == 3, 'case')
        check(len(sha) == 64 and len(bytes.fromhex(sha)) == 32 and sha not in waves, 'wave')
        waves.add(sha)
        data = bytes.fromhex(lines[0])
        check(len(data) == 15-seed%2 and truth.setdefault(seed, data) == data, 'truth')
        a = {tag: fields(tag, line) for tag, line in zip(order, lines[1:], strict=True)}
        check(a['0'][3:] == a['1'][3:], 'observer changed stock')
        cpu, rss, mask, diag, x = a['1']
        raw, votes, parity, seen, defined, skipped, start = diag
        acquired, valid, w, il, k, attempt, eom, end, blocks, output = x
        exact = (MODES[mode] == (w, il) and k == 7 and attempt and eom and
                 end == 8*len(data) and blocks > 0 and output == data)
        group = 'selected' if seed == SELECTED else mode
        c = summary.setdefault(group, Counter())
        c.update(n=1, acquired=acquired, valid=valid, defined=defined, attempted=attempt,
                 blocks=blocks, bytes=len(output), eom=eom, exact=int(exact),
                 wrong=int(eom and not exact), mask_loss=int(exact and w == 0 and mask.bit_count() < 2),
                 il_loss=int(exact and il == 0), stock_ns=a['0'][0], observer_ns=cpu)
        c['peak'] = max(c['peak'], rss, a['0'][1])
        print(seed, mode, diag, 'confirm', mask, x[:9], len(output),
              'exact' if exact else 'wrong' if eom else 'none')
    return summary


def main(out):
    check(not out.is_relative_to(ROOT), 'receipts must stay outside repository')
    if not (out/'pin').exists():
        out.mkdir(mode=0o700)
        cw02.build(out, transform=lambda s: source(s, out), sources=SOURCES)
    cw02.collect(out, BASE, schedule=roster, sources=SOURCES)
    rows = [json.loads((out/f'{s}-{m}.json').read_text()) for s, m, _ in roster(BASE)]
    for group, counts in audit(rows).items():
        print(group, dict(counts))


if __name__ == '__main__':
    main(Path(sys.argv[1]).resolve())
