# SPDX-License-Identifier: GPL-3.0-or-later
"""Cycle 2 of the frozen WID 0 SHORT transient pilot."""
from collections import Counter, defaultdict
import hashlib
import json
from pathlib import Path
import subprocess
import sys

from final605 import checked, trial
import pulse610


def cases():
    for seed, mode, order in pulse610.cases():
        yield [seed+100, mode, order]


def collect(exe, case, directory, delay=2):
    seed, mode, order = case
    wav = directory/'wave'
    args = [exe, seed, 'short', -3, 75, 20, delay, 0, 300, 2700, mode, order, 2, 'write', wav]
    proc = subprocess.run(list(map(str, args)), capture_output=True, text=True,
                          timeout=45, check=True)
    truth, *lines = proc.stdout.splitlines()
    logs = proc.stderr.splitlines()
    for rows in (logs, lines):
        checked(''.join(row[0] for row in rows) == order, 'missing or swapped arm')
    arms = []
    for row, log in zip(sorted(lines), sorted(logs), strict=True):
        name, *counts, got = row.split(' ')
        checked(len(counts) == 13 and name == log.split()[0], 'fields')
        arms.append([list(map(int, counts)), got, list(map(int, log.split()[1:]))])
    return [case, hashlib.sha256(wav.read_bytes()).hexdigest(), truth, arms]


def decision(p, c):
    result = pulse610.decision(p, c)
    if result == 'preliminary pass' and not c['pulse']['matched_repair']:
        return 'stop no repair with an exact ordinary control'
    return result


def report(dest):
    p, c = defaultdict(Counter), defaultdict(Counter)
    hashes, messages, pairs = set(), {}, {}
    peaks = [0, 0]
    for i, case in enumerate(cases()):
        row = json.loads((dest/f'{i:02d}.json').read_text())
        args, digest, truth, arms = row
        seed, mode, _ = case
        digest = bytes.fromhex(digest)
        checked(args == case and len(digest) == 32 and digest not in hashes,
                'case or waveform')
        checked(messages.setdefault(seed, truth) == truth, 'unpaired payload')
        hashes.add(digest)
        pair, cost = pulse610.evaluate(row)
        pairs[seed, mode] = pair
        for j, (counts, _, _) in enumerate(arms):
            peaks[j] = max(peaks[j], counts[12])
        for k in [mode, 'all'] + (['signal'] if mode != 'null' else []):
            p[k][pair] += 1
            c[k].update(cost)
    checked(len(hashes) == 20 and len(messages) == 12, 'coverage')
    for (seed, mode), pair in pairs.items():
        if mode == 'pulse':
            ordinary = pairs[seed, 'dual']
            c[mode]['matched_repair'] += int(pair == 'WE' and ordinary == 'EE')
            c[mode]['matched_wrong'] += int(pair[0] == 'W' and ordinary == 'EE')
            print(seed, pair, ordinary)
    for k in p:
        print(k, dict(p[k]), dict(c[k]))
    print('process high water KiB by arm position', peaks)
    print(decision(p, c))
    return p, c


if __name__ == '__main__':
    if len(sys.argv) != 3:
        raise SystemExit('weak610.py order523 new-private-output')
    src, out = map(Path, sys.argv[1:])
    pulse610.build(src, out)
    trial(out/'probe', out/'results', cases, collect)
    report(out/'results')
