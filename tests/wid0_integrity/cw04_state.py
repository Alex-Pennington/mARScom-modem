# SPDX-License-Identifier: GPL-3.0-or-later
"""First-word dependence on the stock acquisition state versus the sample buffer."""
import hashlib
import json
import math
from pathlib import Path
import subprocess
import sys

from cw04 import HERE, ROOT, PINS, check, classify, identity, replace

SEEDS = (26125604, 26125606, 26125607)
EXPOSURES = ('full', 'late')


def build(dest):
    path = 'third_party/m110-modem/src/m110d'
    def git(*args):
        return subprocess.check_output(['git', '-C', ROOT, *args], text=True).strip()
    check(git('rev-parse', 'HEAD:'+path) == PINS[path]
          and not git('status', '--porcelain', '--', path), 'receiver pin')
    folder = dest/'m110d'
    folder.mkdir(parents=True)
    header = (ROOT/path/'appd_rx.h').read_text()
    anchor = '    explicit AppDRx(RxOptions o) : opt_(o) {}'
    (folder/'appd_rx.h').write_text(replace(header, anchor, anchor+'\n'+(HERE/'cw04_state.inc').read_text()))
    subprocess.run(['g++', '-O2', '-ffp-contract=off', '-std=c++17', '-static', '-pthread',
                    '-I'+str(dest), '-I'+str((ROOT/path).parent), HERE/'cw04_state.cpp',
                    '-o', dest/'state'], check=True, timeout=60)


def effect(words):
    check(set(words) == {(0, 0), (0, 1), (1, 0), (1, 1)}
          and all(len(w) == 5 for w in words.values()), 'first word coverage')
    if len(set(words.values())) == 1:
        return 'invariant'
    if all(words[i, 0] == words[i, 1] for i in (0, 1)):
        return 'state'
    if all(words[0, i] == words[1, i] for i in (0, 1)):
        return 'buffer'
    return 'interaction'


def audit(seed, base, output):
    words, states, outcomes = {}, {}, {}
    check(len(output) == 4 and seed in SEEDS, 'coverage')
    check(base[0][0] == base[1][0], 'truth mismatch')
    truth = bytes.fromhex(base[0][0])
    for line in output:
        cells = line.split()
        check(len(cells) == 17, 'format')
        i, j, acq, valid, wid, il, constraint, votes, parity = map(int, cells[:9])
        check(i in (0, 1) and j in (0, 1) and (i, j) not in words, 'duplicate or invalid arm')
        stock = classify(seed, base[i])
        k, v, p, _, start = base[i][2].split()
        check((acq, valid, wid, il, constraint, votes, parity, cells[9])
              == (1, 1, 0, 1, int(k), int(v), int(p), start) and stock['target'], 'acquisition')
        state = cells[2:11] + cells[14:16]
        check(all(math.isfinite(float(t)) for t in state) and states.setdefault(i, state) == state,
              'unstable state')
        eom, end, blocks = map(int, cells[11:14])
        got = bytes.fromhex(cells[16])
        check(eom in (0, 1) and (end >= 0 if eom else end == -1) and blocks >= 1, 'extent')
        if i == j:
            check((eom, end, blocks, got) == (int(stock['end'] >= 0), stock['end'],
                  stock['blocks'], stock['got']), 'native diagonal mismatch')
        words[i, j] = got[:5]
        mismatch = [sum((a^b).bit_count() for a, b in zip(got[pos:pos+5], truth[pos:pos+5]))
                    for pos in range(0, min(len(got), len(truth)), 5)]
        outcomes[i, j] = (end, blocks, len(got), mismatch)
    return effect(words), states, outcomes


def compare(exe, src, seed):
    paths, claims, pins = [], [], set()
    for mode in EXPOSURES:
        stem = src/f'{seed}-{mode}'
        pin, case, tag, sha, data = json.loads(stem.with_suffix('.json').read_text())
        path = stem.with_suffix('.f64')
        check((case, tag) == (seed, mode) and pin.split(':')[0] == identity()
              and hashlib.sha256(path.read_bytes()).hexdigest() == sha, 'input mismatch')
        paths.append(path)
        claims.append(data)
        pins.add(pin)
    check(len(pins) == 1, 'mixed binaries')
    output = subprocess.check_output([exe, *paths], timeout=10, text=True).splitlines()
    kind, states, outcomes = audit(seed, claims, output)
    print(seed, kind, states, outcomes, flush=True)


if __name__ == '__main__':
    dest = Path(sys.argv[1]).resolve()
    check(not dest.is_relative_to(ROOT), 'private build path')
    if len(sys.argv) == 2:
        build(dest)
    else:
        for case in SEEDS:
            compare(dest/'state', Path(sys.argv[2]).resolve(), case)
