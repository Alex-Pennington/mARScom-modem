# SPDX-License-Identifier: GPL-3.0-or-later
"""Observer only. Screen first/refined equality on disjoint changed recoveries."""
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

from exposed603bf import image, MANIFEST, run, score, pack
from marker604hz import first_marker

PIN = 'a353baa309ba4cdf38cce2fe8121baa280e271ba'


def prior():
    root = Path(__file__).resolve().parent
    values = subprocess.check_output(
        ['git', 'grep', '-I', '-h', '-o', '-E', r'\b4[89][0-9]{5}\b', PIN, '--', '.'],
        cwd=root, text=True)
    return set(map(int, values.split()))


def choose(root):
    files = image(root, MANIFEST)
    skip = prior()
    for order, arch in enumerate(('arm64', 'x86_64'), 1):
        groups = {(snr, outcome): [] for snr in (-5, -3) for outcome in ('EEE', 'WWW')}
        for i in range(648):
            for row in json.loads(files[f'39-{arch}/results/batch-{i:04d}.json'])[2]:
                t, truth, (stock, _) = row
                if t[0] in skip or (order == 2 and t[0] < 4900016):
                    continue
                cell = t[1], score(row)
                if cell in groups and stock[6] > 0:
                    groups[cell].append(row)
        for cell, rows in groups.items():
            def key(row):
                return sha256(f'604ia-{row[0][0]}'.encode()).digest()
            yield order, cell, len(rows), min(rows, key=key, default=None)


def unpack(word):
    if not 0 <= word < 1 << 40:
        raise ValueError('word width')
    return sum(((word >> ((j-6) % 40)) & 1) << (39-j) for j in range(40)).to_bytes(5, 'big')


def evaluate(ref, stock, log):
    stages = [s.split() for s in log if s.startswith('Stage 0 ')]
    calls = [s.split()[2] for s in log if s.startswith('Entered 0 ')]
    positions = [s[2] for s in stages]
    if (len(set(calls)) != len(calls) or len(set(positions)) != len(positions)
            or not set(calls) <= set(positions) or len(calls) != stock[5]
            or len(stages) != stock[4] or stock[7] or stock[:4] != [1, 1, 1, 4*len(ref)]):
        raise ValueError('unmatched recovery stages')
    # Fixed released blocks. Do not extend beyond a lost marker.
    original = bytearray()
    shadow = bytearray()
    changed = []
    truth = (ref + '4b65a5b2').ljust(len(stages)*10, '0')
    for i, s in enumerate(stages):
        first, refined, _, _, out = map(int, s[-5:])
        original.extend(unpack(out))
        protect = first == refined and refined != out
        shadow.extend(unpack(refined if protect else out))
        if refined != out:
            if s[2] not in calls:
                raise ValueError('unattributed change')
            target = pack(truth, i)
            changed.append((i, protect, *((v^target).bit_count() for v in (first, refined, out))))
    n = len(ref)//2
    if (len(changed) != stock[6] or original[:n].hex() != stock[-1]
            or first_marker(original) != 8*n):
        raise ValueError('cannot reconstruct stock')
    if shadow == original:
        verdict = 'unchanged'
    elif first_marker(shadow) != 8*n:
        verdict = 'endpoint changed'
    elif shadow[:n].hex() != ref:
        verdict = 'wrong'
    elif original[:n].hex() == ref:
        verdict = 'exact retained'
    else:
        verdict = 'corrected'
    return changed, verdict


def report(root, exe):
    for order, cell, count, row in choose(root):
        if row is None:
            print(order, cell, 'empty')
            continue
        t, truth, expected = row
        with TemporaryDirectory() as tmp:
            _, (_, ref, arms), log = run(t, order, Path(tmp)/'wave', exe=exe)
        if truth != ref or arms != [a[:8]+a[-1:] for a in expected]:
            raise ValueError('archive mismatch')
        print(t[0], order, cell, count, *evaluate(ref, arms[0], log))


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    report(*map(Path, sys.argv[1:]))
