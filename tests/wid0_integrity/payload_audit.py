# SPDX-License-Identifier: GPL-3.0-or-later
"""Exploratory SHORT payload audit. No changes to the frozen study gate.

Run with one archived predictive.jsonl, or two private verified export roots
(ARM first) after checking digests and pool_gate.py. Print aggregate counts.
"""
from collections import Counter, defaultdict
from hashlib import sha256
import json
from pathlib import Path
import sys

import pool_worker as worker

MASK = (1 << 64) - 1


def fixture(seed):
    """Independent port of appe::Rng stream 13 and the bench's SHORT generator."""
    x = seed ^ (13 * 0xD1B54A32D192ED03)
    state = []
    for _ in range(4):
        x = (x + 0x9E3779B97F4A7C15) & MASK
        z = ((x ^ (x >> 30)) * 0xBF58476D1CE4E5B9) & MASK
        z = ((z ^ (z >> 27)) * 0x94D049BB133111EB) & MASK
        state.append(z ^ (z >> 31))

    def rotate(v, n):
        return ((v << n) & MASK) | (v >> (64 - n))

    def draw(scale):
        a, b, c, d = state
        word = (rotate((b * 5) & MASK, 7) * 9) & MASK
        state[:] = [a ^ d ^ b, b ^ c ^ a, c ^ a ^ ((b << 17) & MASK),
                    rotate(d ^ b, 45)]
        return int(((word >> 11) + 1) / (1 << 53) * scale)

    return bytes(32 + draw(95) for _ in range(12 + draw(49))).hex()


def block_errors(truth, a, b):
    if len(truth) != len(a) or len(a) != len(b):
        raise ValueError('unaligned payloads')
    # 40 payload bits per SHORT block. Count the partial tail only up to EOM.
    for i in range(0, len(truth), 10):
        ref, stock, locked = (int(v[i:i+10], 16) for v in (truth, a, b))
        old, new = ref ^ stock, ref ^ locked
        yield (old.bit_count(), new.bit_count(), (old & ~new).bit_count(),
               (new & ~old).bit_count())


def count(row, counts):
    t, truth, (a, p) = row
    if truth != fixture(t[0]):
        raise ValueError(f'fixture mismatch at seed {t[0]}')
    stock, _, locked = worker.score(row)
    counts['pairs'] += 1
    counts[stock + locked] += 1
    if t[8] == 'null' or not (a[1] and p[1] and a[2] and p[2]
                              and a[3] == p[3] == len(truth)*4):
        return
    counts['aligned'] += 1
    if a[-1] == p[-1]:
        return
    counts['changed_' + stock + locked] += 1
    if stock + locked != 'WW':
        return
    blocks = list(block_errors(truth, a[-1], p[-1]))
    old, new, fixed, added = map(sum, zip(*blocks))
    counts['improved' if new < old else 'worsened' if new > old else 'tied'] += 1
    counts['bits_before'] += old
    counts['bits_after'] += new
    counts['repaired_bits'] += fixed
    counts['introduced_bits'] += added
    counts['pairs_with_both'] += int(fixed > 0 and added > 0)
    counts['pairs_with_added_errors'] += int(added > 0)
    counts['pairs_with_clean_block_damaged'] += int(any(
        x == 0 and y > 0 for x, y, _, _ in blocks))
    counts['pairs_with_unchanged_bad_block'] += int(any(
        x and not (f or h) for x, y, f, h in blocks))


def archived(path):
    from predictive_report import digest, jobs
    rows = [json.loads(line) for line in Path(path).read_text().splitlines()]
    if ([t for t, arms in rows] != list(jobs()) or
            digest(rows) != 'c8880b91ba8bf5e14990adca17758e7c693e85b9cd93d05fce093282872faf04'):
        raise ValueError('archive digest or roster')
    for t, arms in rows:
        row = [t, fixture(t[0]), [v[1:] for v in arms]]
        if worker.score(row)[:2] != ''.join(v[0] for v in arms):
            raise ValueError('archived status mismatch')
        yield row


def exports(arm, x86):
    from pool_gate import batch, gate, roster
    from pool_verify import verify, w
    result = gate(arm, x86)
    if not result['checks']['bridge_match']:
        raise ValueError('resolve bridge discrepancies first')
    original = w['batch']
    try:
        w['batch'] = batch
        for root, arch, key in [(arm, 'aarch64', 'arm'), (x86, 'x86_64', 'x86')]:
            digests = []
            for name, seed in roster(arch):
                path = Path(root) / name / 'result.json'
                before = sha256(path.read_bytes()).hexdigest()
                rows = verify(path, name, seed, arch)
                if sha256(path.read_bytes()).hexdigest() != before:
                    raise ValueError('changed receipt')
                digests.append(f'{name} {before}')
                for row in rows:
                    yield arch, row
            data = ('\n'.join(sorted(digests)) + '\n').encode()
            if sha256(data).hexdigest() != result[key]['digest']:
                raise ValueError('changed export since gate')
    finally:
        w['batch'] = original


def group(t):
    if t[0] == 4540999:
        return 'smoke'
    if t[0] >= 5000000:
        return 'bridge'
    if 4900000 <= t[0] < 4900016:
        return 'pilot'
    if t[8] != 'dual':
        return t[8]
    return 'strong' if t[1] == 8 else 'primary'


if __name__ == '__main__':
    if len(sys.argv) not in (2, 3):
        sys.exit('supply predictive.jsonl or ARM_EXPORT X86_EXPORT')
    source = (exports(*sys.argv[1:]) if len(sys.argv) == 3 else
              (('archive', row) for row in archived(sys.argv[1])))
    groups = defaultdict(Counter)
    for arch, row in source:
        count(row, groups[arch + '/' + group(row[0])])
    print(json.dumps(groups, indent=2, sort_keys=True))
