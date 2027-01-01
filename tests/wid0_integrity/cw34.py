# SPDX-License-Identifier: GPL-3.0-or-later
"""Counterfactual admission checks, never alter the native checksum or payload."""
from collections import Counter
from pathlib import Path
import sys

from cw01_stock import check

SEEDS = (26133304, 26133404)
KINDS = ('single', 'negative', 'nine', 'cut')


def flag(valid, shape, votes, parity, start, size):
    return bool(valid and shape == 'single-fixed' and votes == 1 and parity and start >= size)


def inspect(rows):
    summary = {k: Counter() for k in KINDS}
    expected = [(s, w, k) for s in SEEDS for w in (0, 1) for k in KINDS]
    for (seed, wid, kind), line in zip(expected, rows, strict=True):
        a = line.split()
        check(len(a) == 21 and a[:3] == [str(seed), str(wid), kind], 'identity')
        size, shape, start = int(a[3]), a[4], float(a[12])
        valid, raw, mode, votes, parity, seen, count = map(int, a[5:12])
        marked, attempt, blocks, length, end, exact, cpu, peak = map(int, a[13:])
        check(cpu > 0 and peak > 0 and 0 <= exact <= end <= 1, 'receipt')
        check(marked == flag(valid, shape, votes, parity, start, size), 'flag drift')
        if marked:
            check(seen == 1 and count > 0, 'outside without nonzero count')
        ident = valid and raw == (17 if wid == 0 else 83) and mode == wid
        v = summary[kind]
        v.update(rows=1, identified=int(ident), marked=marked, attempts=attempt,
                 exact=exact, wrong=end-exact, cpu_ns=cpu,
                 outside=int(bool(valid and start >= size)), lost_exact=marked*exact,
                 nonzero=int(bool(ident and count > 0)))
        v['peak'] = max(v['peak'], peak)
    return summary


def passed(s):
    return (all(s[k]['rows'] == 4 and not s[k]['wrong'] for k in KINDS)
            and all(not s[k]['marked'] for k in ('single', 'nine', 'cut'))
            and all(s[k]['identified'] == s[k]['exact'] == 4 for k in ('single', 'nine'))
            and not s['cut']['exact'] and s['cut']['outside'] > 0
            and s['negative']['marked'] == s['negative']['identified'] == 4)


if __name__ == '__main__':
    stats = inspect(Path(sys.argv[1]).read_text().splitlines())
    for k, v in stats.items():
        print(k, dict(v))
    if not passed(stats):
        sys.exit(3)
