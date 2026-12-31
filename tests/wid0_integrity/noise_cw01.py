# SPDX-License-Identifier: GPL-3.0-or-later
"""Is a lock on treated CW noise present on the underlying noise too?"""
from collections import Counter
import json
from pathlib import Path
import sys

import cw01
from final605 import build, checked, collect, trial
from order523 import change


def fixture(src):
    # Keep the original expected-ID field. Trace the final WID of any type.
    return change(cw01.fixture(src), r'"%c %d\n",*arm,changed',
                  r'"%c %d %d %d %d %d\n",*arm,changed,int(r.wid.checksum_ok),'
                  'int(r.wid.waveform),int(r.wid.interleaver),r.wid_votes')


def cases():
    for i in range(8):
        for k, mode in enumerate(('null', 'nullcw')):
            yield [26124600+i, mode, '10' if (i+k)%2 else '01']


def summary(rows):
    seen, counts = set(), Counter()
    failed = []
    for row, case in zip(rows, cases(), strict=True):
        key, digest, truth, arms = row
        seed, mode, _ = case
        checked(key == case and len(bytes.fromhex(digest)) == 32 and digest not in seen, 'identity')
        seen.add(digest)
        checked(len(bytes.fromhex(truth)) == 15-seed%2 and len(arms) == 2, 'fixture')
        for j, (v, data, aux) in enumerate(arms):
            mhz, checksum, wid, interleaver, votes = aux
            checked(len(v) == 13 and v[0] in (0, 1) and min(v[8], v[12]) > 0, 'metrics')
            checked(checksum in (0, 1) and votes >= 0 and (j or mhz == 0), 'traces')
            arm = mode+('_trial' if j else '_stock')
            counts[arm+'_lock'] += v[0]
            counts[arm+'_ns'] += v[8]
            counts[arm+'_checksum'] += checksum
            counts[arm+'_voted'] += votes > 0
            counts['rss_kib'] = max(counts['rss_kib'], v[12])
            if checksum or v[1:5] != [0, 0, -1, 0] or data:
                failed.append((seed, arm, checksum, wid, interleaver, votes, v[1:5], len(data)//2))
        (a, x, u), (b, y, w) = arms
        if mode == 'null':
            checked(not w[0] and (a[:8], x, u) == (b[:8], y, w), 'plain activation or change')
            plain, original, baseline = a[0], truth, u[1:]
        else:
            checked(truth == original and 300000 <= w[0] <= 2700000, 'pair or tone')
            counts[f'plain_stock_trial_{plain}{a[0]}{b[0]}'] += 1
            counts['extra'] += b[0] > plain
            counts['lost'] += b[0] < plain
            counts['changed_wid_trace'] += w[1:] != baseline
            counts['new_vote'] += w[-1] > 0 and baseline[-1] == 0
    return dict(counts), failed


def report(dest):
    rows = [json.loads((dest/f'{i:02d}.json').read_text()) for i, _ in enumerate(cases())]
    result, failures = summary(rows)
    print(json.dumps([result, failures], sort_keys=True))
    checked(not failures and not result['extra'], 'noise gate failed')


if __name__ == '__main__':
    src, out = map(Path, sys.argv[1:])
    build(src, out, (fixture, lambda s: s, lambda s: s))
    trial(out/'probe', out/'pairs', cases, collect)
    report(out/'pairs')
