# SPDX-License-Identifier: GPL-3.0-or-later
"""Selected diagnostic. Run in private scratch after lineage603.py."""
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

from bridge726 import FIELDS, SHARED
from flat_receipts import MANIFEST, image
import order523


def reduced(row):
    t, truth, arms = row
    return [t, truth, [r[:8]+r[-1:] for r in arms]]


def select(files):
    lanes = []
    for suffix in ('arm64', 'x86_64'):
        rows = {}
        for i in range(699, 708):
            data = files[f'39-{suffix}/results/batch-{i:04d}.json']
            for row in json.loads(data)[2]:
                rows[row[0][0]] = reduced(row)
        assert set(rows) == SHARED
        lanes.append(rows)
    selected = {}
    for s in sorted(SHARED):
        a, b = [d[s] for d in lanes]
        assert a[:2] == b[:2]
        field = next((f for x, y in zip(a[2], b[2])
                      for f, u, v in zip(FIELDS, x, y, strict=True) if u != v), None)
        if field is None:
            field = 'same'+str(a[2][0][2])
        selected.setdefault(field, (a, b))
    return selected


def test(root):
    for field, (arm, x86) in select(image(root, MANIFEST)).items():
        with TemporaryDirectory() as temp:
            a, b = Path(temp)/'a', Path(temp)/'b'
            real = order523.run(arm[0], 1, a)
            imag = order523.run(arm[0], 2, b)
            assert real[0] != imag[0]
            assert order523.run(arm[0], 2, a, True) == real
            assert order523.run(arm[0], 1, b, True) == imag
            print(field, arm[0][0], 'real matches arm/x86', real[1] == arm,
                  real[1] == x86, 'imag matches arm/x86', imag[1] == arm,
                  imag[1] == x86, flush=True)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    test(Path(sys.argv[1]))
