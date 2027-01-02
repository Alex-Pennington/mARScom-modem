# SPDX-License-Identifier: GPL-3.0-or-later
"""Cycle two on the saved CW64 bypass. No receiver calls or end-guided tuning."""
from pathlib import Path
import sys

import numpy as np

from cw01_stock import check
from cw62_audio import tables
from cw63_word import decode
from cw64_audit import fit, marker, native, read, words

OFFSETS = np.arange(-24, 25)


def bank(x, start, hz, pulse):
    """All shifted windows still fall strictly inside their own symbol."""
    index = (start+OFFSETS[:, None, None]+128*np.arange(40)[None, :, None]
             + np.arange(32, 96)[None, None, :])
    check(start >= 0 and start+5120 <= len(x), 'incomplete word')
    samples = x[index]
    energy = np.sum(samples**2, axis=2)
    check(np.isfinite(energy).all() and energy.min() > 0, 'sample energy')
    ref = pulse*np.exp(2j*np.pi*hz*np.arange(32, 96)/9600)
    z = np.einsum('sjk,jlk->sjl', samples, ref.conj())
    return abs(z)**2/energy[:, :, None]


def select(metrics, target):
    """Only the opposite parity enters this choice."""
    check(metrics.shape == (49, 40, 4) and target in (0, 1), 'parity')
    score = metrics[:, 1-target::2].max(axis=2).mean(axis=1)
    check(np.isfinite(score).all(), 'timing evidence')
    return min(range(len(score)), key=lambda k: (-score[k], abs(OFFSETS[k]), OFFSETS[k]))


def estimate(x, start, hz, pulse):
    baseline, shifted, offsets = [], [], []
    for j in range(min(4, (len(x)-start)//5120)):
        values = bank(x, start+5120*j, hz, pulse)
        baseline.append(values[24])
        result = np.empty((40, 4))
        choice = []
        for target in (0, 1):
            k = select(values, target)
            choice.append(int(OFFSETS[k]))
            result[target::2] = values[k, target::2]
        shifted.append(result)
        offsets.append(choice)
    return baseline, shifted, offsets


def check_prefix(root, binary, word):
    basis, pulse = tables(binary)
    ok = True
    checks = 0
    for n, m in [(26143604, 'clean'), (26143605, 'clean'),
                 (26143604, 'cut'), (26143605, 'cut'), (26143604, 'dual')]:
        _, _, data, msg, a, b, _ = read(root, n, m)
        x = np.frombuffer(data, np.float64)
        start = round(float(a[2].split()[15]))
        check(native(a) == native(b), 'arm mismatch')
        hz = fit(x, start, native(a)[0], basis, pulse)
        fixed, trial, offsets = estimate(x, start, hz, pulse)
        combined = decode(word, fixed+trial)
        before, after = combined[:len(fixed)], combined[len(fixed):]
        expected = words(msg)[:3 if m == 'cut' else 4]
        check(len(before) == len(after) == len(expected), 'extent')
        original, revised = [[(w ^ t).bit_count() for w, t in zip(v, expected)]
                             for v in (before, after)]
        check(original == ([0, 0, 23, 24] if m == 'dual' else [0]*len(expected)),
              'fixed control changed')
        end = marker(after)
        stable = all(abs(i-k) <= 2 for (i, k), d in zip(offsets, original) if d)
        good = after == expected and end == (-1 if m == 'cut' else len(msg)*8)
        ok = ok and good and stable
        checks += int(good)
        print(n, m, hz, offsets, original, revised, 'end', end, 'stable', stable)
    print('exact including complete cut words', checks, 'of 5', 'supported', ok)
    return 0 if ok else 3


if __name__ == '__main__':
    sys.exit(check_prefix(*(Path(p).resolve() for p in sys.argv[1:])))
