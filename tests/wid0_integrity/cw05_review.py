# SPDX-License-Identifier: GPL-3.0-or-later
"""Read CW05 receipts. No waveform generation or receiver calls."""
from collections import Counter
import json
from pathlib import Path
import sys

import cw05 as c

EOM = bytes.fromhex('4b65a5b2')


def compare(x, truth, wid):
    bits = sum((a ^ b).bit_count() for a, b in zip(x.got, truth))
    if not x.eom:
        return 'missing', bits
    if (x.acq, x.ok, x.wid, x.il, x.k, x.attempt, x.end, len(x.got)) != (
            1, 1, wid, 1, 7, 1, 8*len(truth), len(truth)):
        return 'other end', bits
    return ('wrong' if bits else 'exact'), bits


def extent(got, truth):
    marker = got[len(truth):len(truth)+4]
    return len(marker)*8, sum((a ^ b).bit_count() for a, b in zip(marker, EOM))


def review(out, old):
    pin = c.cw02.pin(out, c.FILES)
    seen, payloads = set(), {}
    for g in range(3):
        totals = Counter()
        for seed, mode in c.roster(g):
            stem = f'{seed}-{mode}'
            key, n, m, digest, size, lines = json.loads((out/(stem+'.json')).read_text())
            prior = None
            if not g:
                _, a, b, h, prior = json.loads((old/(stem+'.json')).read_text())
                c.check((a, b, h) == (seed, mode, c.OLD[seed, mode]), 'saved control')
            c.check((key, n, m) == (pin, seed, mode) and digest not in seen
                    and len(bytes.fromhex(digest)) == 32 and (g or digest == c.OLD[seed, mode]),
                    'source, roster or digest')
            seen.add(digest)
            truth = bytes.fromhex(lines[0].split()[0])
            c.check(payloads.setdefault(seed, truth) == truth, 'payload mismatch')
            counts, pair, x, alt = c.audit(seed, mode, size, lines, prior)
            c.check(not counts['accepted'], 'review assumes all trials returned stock')
            if mode.startswith('null'):
                continue
            state, bits = compare(x, truth, int(mode.startswith('other')))
            totals[mode+'_'+state] += 1
            if state != 'exact':
                print(seed, mode, state, 'bytes', len(x.got), 'prefix errors', bits,
                      'marker bits and errors', extent(x.got, truth) if not x.eom else None,
                      'bad byte indices', [i for i, (a, b) in enumerate(zip(x.got, truth)) if a != b])
        print(g, dict(totals))


if __name__ == '__main__':
    review(Path(sys.argv[1]), Path(sys.argv[2]))
