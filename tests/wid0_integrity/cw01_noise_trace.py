# SPDX-License-Identifier: GPL-3.0-or-later
"""R06. Separate an acquired lock, a valid header and a payload attempt."""
from pathlib import Path
from tempfile import TemporaryDirectory
import hashlib
import json
import subprocess
import sys

import cw01_stock as stock
from cw01_stock import check

SEEDS = (26124336, 26124700, 26124701, 26124702, 26124703)


def trace(out):
    for seed in SEEDS:
        for mode in ('null', 'nullcw'):
            path = out/f'{mode}-{seed}.json'
            if path.exists():
                continue
            order = '10' if (seed+int(mode == 'nullcw'))%2 else '01'
            with TemporaryDirectory(dir=out) as td:
                w = Path(td)/'wave'
                proc = subprocess.run([out/'check', str(seed), mode, order, w], text=True,
                                      capture_output=True, timeout=30, check=True)
                digest = hashlib.sha256(w.read_bytes()).hexdigest()
                record = [seed, mode, digest, proc.stdout.splitlines(), proc.stderr.splitlines()]
                temp = Path(td)/'record'
                temp.write_text(json.dumps(record))
                temp.rename(path)


def inspect_row(seed, mode, row):
    s, kind, digest, data, logs = row
    check((s, kind) == (seed, mode) and len(bytes.fromhex(digest)) == 32, 'identity')
    check(len(data) == 3 and len(logs) == 2 and len(bytes.fromhex(data[0])) == 15-seed%2, 'rows')
    order = '10' if (seed+int(mode == 'nullcw'))%2 else '01'
    check(''.join(x[0] for x in data[1:]) == ''.join(x[0] for x in logs) == order, 'order')
    result = []
    for name, line, log in zip('01', sorted(data[1:]), sorted(logs), strict=True):
        _, fields, fit, cpu, rss = stock.arm(line, name, b'', False)
        acq, valid, wid, il, attempt, eom, end, blocks, got = fields
        tag, *nums, shape, skip = log.split(' ', 9)
        raw, constraint, votes, parity, start, frames, eq = map(int, nums)
        check(tag == name and min(votes, frames) >= 0, 'metadata')
        check(all(t in (0, 1) for t in (parity, start, eq)), 'flags')
        check(bool(fit) == (name == '1' and mode == 'nullcw'), 'activation')
        if wid >= 0:
            check((raw >> 6, raw >> 4 & 3, 9 if raw & 8 else 7) == (wid, il, constraint), 'WID')
            # Independently reconstruct the three parity bits from the upper seven.
            parity_word = sum(((raw & mask).bit_count() % 2) << bit
                              for bit, mask in enumerate((0x38, 0xe0, 0x380)))
            check(valid == int(parity_word == raw & 7), 'checksum')
        else:
            check(not valid and not votes, 'absent field')
        result.append(dict(lock=acq, checksum=valid, wid=wid, il=il, attempt=attempt,
                           eom=eom, blocks=blocks, size=len(got), shape=shape, skip=skip,
                           constraint=constraint, votes=votes, parity=parity, start=start,
                           frames=frames, eq=eq, cpu=cpu, rss=rss))
    if kind == 'null':
        check(all(result[0][k] == result[1][k] for k in result[0] if k not in ('cpu', 'rss')),
              'plain mismatch')
    return result


def report(out):
    seen, messages = set(), {}
    totals = stock.Counter()
    failures = []
    for seed in SEEDS:
        for mode in ('null', 'nullcw'):
            row = json.loads((out/f'{mode}-{seed}.json').read_text())
            check(row[2] not in seen and row[3][0] == messages.setdefault(seed, row[3][0]),
                  'duplicate or unmatched')
            seen.add(row[2])
            for i, fields in enumerate(inspect_row(seed, mode, row)):
                for key in ('lock', 'checksum', 'attempt', 'blocks', 'size', 'eom', 'cpu'):
                    totals[f'{mode}_{i}_{key}'] += fields[key]
                totals['peak_kib'] = max(totals['peak_kib'], fields['rss'])
                if any(fields[k] for k in ('checksum', 'attempt', 'blocks', 'size', 'eom')):
                    failures.append((seed, mode, i, fields))
    print(json.dumps(dict(totals=totals, exceptions=failures), sort_keys=True))


if __name__ == '__main__':
    directory = Path(sys.argv[1]).resolve()
    stock.build(directory)
    trace(directory)
    report(directory)
