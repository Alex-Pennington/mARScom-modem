# SPDX-License-Identifier: GPL-3.0-or-later
"""CW31. Read-only counterfactual on the stopped CW30 experiment."""
from collections import Counter
from contextlib import redirect_stdout
from io import StringIO
import json
from pathlib import Path
import sys

from cw01_stock import check
import cw28
import cw30


def stable(payload, blocks, words):
    """Require three matching stages per accepted native payload word."""
    native = [s.split() for s in words if s.startswith('0 ')]
    check(blocks >= 2 and len(payload) == 5*blocks and len(native) == blocks+1,
          'missing-end scope')
    for i, fields in enumerate(native[:blocks]):
        check(len(fields) == 7, 'stage count')
        first, second, final = map(int, fields[4:])
        check(final == int.from_bytes(payload[5*i:5*i+5], 'big'), 'native bytes')
        if first != final or second != final:
            return False
    return True


def score(n, mode, lines, records):
    c = cw28.cw08.c
    x, trial = map(c.parse, lines[1:3])
    views = [cw28.alternative(s) for s in lines[3:5]]
    words = lines[7:]
    check(cw28.expected(x, views, words, records) == trial, 'old trial')
    active = any(v[1] for v in views)
    permitted = not active or stable(x.got, x.blocks, words)
    screened = trial if permitted else x

    # Truth is used only after the decision. Require the original safety
    # stop on precisely the recorded observation. It remains a failed run.
    failed = False
    try:
        with redirect_stdout(StringIO()):
            cw28.assess(n, cw30.SHORT.get(mode, mode), lines, records)
    except ValueError as e:
        if str(e) != 'wrong observation':
            raise
        failed = True
    check(failed == ((n, mode) == (26132304, 'third')), 'unexpected safety status')
    truth = bytes.fromhex(lines[0].split()[0])
    check(screened == trial, 'changed delivery')
    out = Counter(rows=1, active=int(active), skipped=int(not permitted))
    if screened != x:
        check(not x.eom and c.classify(screened, truth) == 'E'
              and (n, mode) == (26132104, 'combined'), 'lost or unsafe change')
        out['added_exact'] += 1
    if active:
        for _, _, v in views:
            if v.eom:
                check(v.raw == x.raw and v.got.startswith(x.got), 'copy drift')
                state = c.classify(v, truth)
                check(permitted == (state == 'E'), 'unsafe or lost observation')
                out['kept_exact' if permitted else 'blocked_wrong'] += 1
    return out


def audit(root, build):
    key = cw30.pin(build, cw30.FILES)
    check((build/'pin').read_text() == key, 'build changed')
    roster = cw30.roster(0) + cw30.roster(1)[:3]
    check({p.name for p in root.iterdir()} == {f'{n}-{m}' for n, m in roster}, 'coverage')
    seen, messages, totals = set(), {}, Counter()
    for n, m in roster:
        folder = root/f'{n}-{m}'
        k, seed, mode, sha, lines, records = json.loads((folder/'row.json').read_text())
        check((k, seed, mode) == (key, n, m) and sha not in seen
              and cw30.digest(folder/'wave') == sha, 'identity')
        seen.add(sha)
        msg = lines[0].split()[0]
        check(messages.setdefault(n, msg) == msg and len(set(messages.values())) == len(messages),
              'payload pairing')
        totals.update(score(n, m, lines, records))
    print(dict(totals))
    check(totals['rows'] == 27 and totals['blocked_wrong'] == 2 and
          totals['added_exact'] == 1 and totals['kept_exact'] >= 2, 'screen failed')


if __name__ == '__main__':
    check(len(sys.argv) == 3, 'CW30 receipts and CW30 build required')
    audit(Path(sys.argv[1]), Path(sys.argv[2]))
